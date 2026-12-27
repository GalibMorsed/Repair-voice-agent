"""Demo: the SQL query, one saved document, the human-handoff query and the double-booking guard."""
import json
import os
from pathlib import Path

import psycopg
from pymongo import MongoClient

ROOT = Path(__file__).parent.parent
from dotenv import load_dotenv
load_dotenv(ROOT / '.env')
pg = psycopg.connect(os.getenv("POSTGRES_URL", "postgresql://postgres:postgres@localhost:5432/repair"), autocommit=True)
db = MongoClient(os.getenv("MONGO_URL", "mongodb://localhost:27017"))["repair"]
print("== SQL: schedule by technician ==")
for row in pg.execute((ROOT / "db" / "queries.sql").read_text(encoding="utf-8")):
    print(" | ".join(map(str, row)))
print("\n== Mongo: one saved document ==")
print(json.dumps(db.extracted.find_one({"visit_id": "V03"}, {"_id": 0}), default=str, indent=1, ensure_ascii=False))
print("\n== Mongo: cases sent to a human ==")
for d in db.decision_logs.find({"needs_human": True, "agent": "decision"}, {"_id": 0, "visit_id": 1, "reason": 1}):
    print(d)
print("\n== Double booking attempt ==")
try:
    pg.execute("INSERT INTO final_schedule (visit_date,slot,technician_id,visit_id,status,reason) "
               "SELECT visit_date,slot,technician_id,'V06','confirmed','test' FROM final_schedule LIMIT 1")
    print("BUG: insert succeeded")
except psycopg.errors.UniqueViolation as error:
    print("Rejected:", error.diag.constraint_name)
