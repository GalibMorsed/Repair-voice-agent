import argparse
import json
from pathlib import Path

from dotenv import load_dotenv
from langgraph.types import Command

from app.graph import build
from app.llm import model_name
from app.store import DbStore, MemoryStore

ROOT = Path(__file__).parent


def load():
    return json.loads((ROOT / "data" / "mock.json").read_text(encoding="utf-8"))


def run(data, store, visits=None, **options):
    graph = build(data, store, **options)
    config = {"configurable": {"thread_id": "day"}, "recursion_limit": 200,
              "run_name": "visit-confirmation", "tags": [model_name()]}
    state = graph.invoke({"visits": visits or data["visits"], "index": 0, "results": []}, config)
    if "__interrupt__" in state:
        print("\nPAUSED for human review:")
        for q in state["human_queue"]:
            print(f"  P{q['priority']} {q['ref']}: {q['reason']}")
        state = graph.invoke(Command(resume=input("Reviewer note: ")), config)
    return state


if __name__ == "__main__":
    load_dotenv()
    p = argparse.ArgumentParser()
    p.add_argument("--no-db", action="store_true")
    p.add_argument("--reset", action="store_true", help="wipe mock data first")
    p.add_argument("--review", action="store_true", help="pause for a human at the end")
    p.add_argument("--interactive", metavar="VISIT_ID", help="play the customer yourself")
    a = p.parse_args()
    data = load()
    store = MemoryStore() if a.no_db or a.interactive else DbStore(data, a.reset)
    visits = [v for v in data["visits"] if v["visit_id"] == a.interactive] if a.interactive else None
    if a.interactive:  # keep the other bookings so the schedule stays realistic
        data["visits"] = visits
    state = run(data, store, visits, interactive=bool(a.interactive), review=a.review)
    print(f"\nModel: {model_name()}\n\nSCHEDULE")
    for s in sorted(state["schedule"], key=lambda s: (s["technician_id"], s["slot"])):
        print(f"  {s['technician_id']} {s['slot']} {s['ref']:4} {s['status']:14} {s['reason']}")
    print("\nHUMAN QUEUE")
    for q in state["human_queue"]:
        print(f"  P{q['priority']} {q['ref']}: {q['reason']}")
