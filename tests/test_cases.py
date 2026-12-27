import pytest

from app import rag
from app.store import MemoryStore
from main import load, run


@pytest.fixture(scope="module")
def out():
    store = MemoryStore()
    state = run(load(), store)
    return (state, {r["case"]: r for r in state["results"] if r["case"]},
            {s["ref"]: s for s in state["schedule"]}, store)


def test_cases(out):
    _, case, row, store = out
    assert case[1]["outcome"] == "wrong_key" and case[1]["responses"] == ["7", "7", "7"]
    assert case[2]["responses"] == ["no_answer", "no_answer"] and row["V05"]["status"] == "pending_human"
    assert case[3]["details"]["not_available"] and "V06" not in row
    assert row["V07"]["slot"] == "14-16" and row["V07"]["status"] == "pending_human"
    assert "full" in row["V08"]["reason"] and row["V08"]["slot"] == "14-16"
    assert case[6]["details"]["urgent"]
    assert case[7]["faq"][0]["known"] is False
    assert "C09" in store.blocked


def test_urgent_is_first(out):
    assert out[0]["human_queue"][0]["ref"] == "V03"


def test_waitlist_fills_freed_slots(out):
    assert out[2]["W1"]["slot"] == "11-13" and out[2]["W2"]["slot"] == "16-18"


def test_no_double_booking(out):
    keys = [(s["slot"], s["technician_id"]) for s in out[0]["schedule"]]
    assert len(keys) == len(set(keys))


def test_known_faq():
    assert rag.ask("what is the visit charge")[1]


def test_model_failure_goes_to_human_and_keeps_safety(monkeypatch):
    monkeypatch.setenv("SIMULATE_LLM_FAILURE", "1")
    data = load()
    state = run(data, MemoryStore(), [data["visits"][2]])
    assert "extraction_failed" in state["results"][0]["flags"]
    assert state["human_queue"][0]["priority"] == 1
