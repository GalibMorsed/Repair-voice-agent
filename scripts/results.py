"""Writes docs/test_results.md from a real run."""
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
from dotenv import load_dotenv  # noqa: E402

from app.llm import model_name  # noqa: E402
from app.store import MemoryStore  # noqa: E402
from main import load, run  # noqa: E402

load_dotenv()
state = run(load(), MemoryStore())
rows = sorted((r for r in state["results"] if r["case"]), key=lambda r: r["case"])
queued = {q["ref"] for q in state["human_queue"]}
out = [f"# Results for the 8 test cases\n\nModel: `{model_name()}`\n",
       "| Case | Visit | Keys received | Outcome | Decision | Human |", "|---|---|---|---|---|---|"]
for r in rows:
    out.append(f"| {r['case']} | {r['visit_id']} | {', '.join(r['responses'])} | {r['outcome']} | "
               f"{r['decision']} | {'yes' if r['visit_id'] in queued else 'no'} |")
for r in rows:
    out.append(f"\n## Case {r['case']} transcript\n")
    out += [f"- **{t['speaker']}:** {t['text'] or '(no response)'}" for t in r["transcript"]]
(ROOT / "docs" / "test_results.md").write_text("\n".join(out) + "\n", encoding="utf-8")
