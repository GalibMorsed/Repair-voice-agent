import os
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).parent.parent
now = lambda: datetime.now(timezone.utc)


class MemoryStore:
    """Used by the tests and --no-db."""

    def __init__(self):
        self.blocked, self.logs, self.calls = set(), [], []

    def is_blocked(self, customer_id):
        return customer_id in self.blocked

    def handoff(self, case, priority, reason):
        self.logs.append({"visit_id": case["visit_id"], "needs_human": True, "priority": priority, "reason": reason})

    def save_call(self, case):
        self.calls.append(case)
        if case["details"].get("do_not_call"):
            self.blocked.add(case["customer_id"])

    def save_decisions(self, results, schedule, queue):
        pass

    def log_review(self, answer):
        self.logs.append({"review": answer})


class DbStore(MemoryStore):
    def __init__(self, data, reset=False):
        import psycopg
        from pymongo import MongoClient
        super().__init__()
        self.day = date.today() + timedelta(days=1)
        self.pg = psycopg.connect(os.getenv("POSTGRES_URL", "postgresql://postgres:postgres@localhost:5432/repair"), autocommit=True)
        client = MongoClient(os.getenv("MONGO_URL", "mongodb://localhost:27017"), serverSelectionTimeoutMS=3000)
        self.mongo = client["repair"]
        self.pg.execute((ROOT / "db" / "schema.sql").read_text(encoding="utf-8"))
        if reset:  # mock data only: never do this on real data
            self.pg.execute("TRUNCATE final_schedule, call_responses, waiting_list, visits, technicians, customers RESTART IDENTITY")
            client.drop_database("repair")
        for c in data["visits"] + data["waiting_list"]:
            self.pg.execute("INSERT INTO customers (customer_id,name,phone) VALUES (%s,%s,%s) ON CONFLICT DO NOTHING",
                            (c["customer_id"], c["name"], c["phone"]))
        for t in data["technicians"]:
            self.pg.execute("INSERT INTO technicians VALUES (%s,%s) ON CONFLICT DO NOTHING", (t["technician_id"], t["name"]))
        for v in data["visits"]:
            self.pg.execute("INSERT INTO visits VALUES (%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING",
                            (v["visit_id"], v["customer_id"], self.day, v["slot"], v["appliance"]))
        for w in data["waiting_list"]:
            self.pg.execute("INSERT INTO waiting_list VALUES (%s,%s,%s) ON CONFLICT DO NOTHING",
                            (w["waitlist_id"], w["customer_id"], w["preferred_slot"]))

    def is_blocked(self, customer_id):
        return self.pg.execute("SELECT do_not_call FROM customers WHERE customer_id=%s", (customer_id,)).fetchone()[0]

    def handoff(self, case, priority, reason):
        self.mongo.decision_logs.insert_one({"visit_id": case["visit_id"], "agent": "handoff", "needs_human": True,
                                             "priority": priority, "reason": reason, "at": now()})

    def save_call(self, case):
        for i, response in enumerate(case["responses"], 1):
            self.pg.execute("INSERT INTO call_responses (visit_id,attempt,response,outcome) VALUES (%s,%s,%s,%s)",
                            (case["visit_id"], i, response, case["outcome"]))
        if case["details"].get("do_not_call"):
            self.pg.execute("UPDATE customers SET do_not_call=TRUE WHERE customer_id=%s", (case["customer_id"],))
        self.mongo.transcripts.insert_one({"visit_id": case["visit_id"], "turns": case["transcript"], "at": now()})
        self.mongo.extracted.insert_one({"visit_id": case["visit_id"], "details": case["details"],
                                         "faq": case["faq"], "flags": case["flags"], "at": now()})

    def save_decisions(self, results, schedule, queue):
        with self.pg.transaction():  # all or nothing
            self.pg.execute("DELETE FROM final_schedule WHERE visit_date=%s", (self.day,))
            for s in schedule:
                is_wait = s["ref"].startswith("W")
                self.pg.execute(
                    "INSERT INTO final_schedule (visit_date,slot,technician_id,visit_id,waitlist_id,status,reason) "
                    "VALUES (%s,%s,%s,%s,%s,%s,%s)",
                    (self.day, s["slot"], s["technician_id"], None if is_wait else s["ref"],
                     s["ref"] if is_wait else None, s["status"], s["reason"]))
        human = {q["ref"] for q in queue}
        refs = [(r["visit_id"], r["decision"]) for r in results]
        refs += [(s["ref"], s["reason"]) for s in schedule if s["ref"].startswith("W")]
        self.mongo.decision_logs.insert_many([{"visit_id": ref, "agent": "decision", "needs_human": ref in human,
                                               "reason": reason, "at": now()} for ref, reason in refs])

    def log_review(self, answer):
        self.mongo.decision_logs.insert_one({"agent": "human_review", "needs_human": False, "note": answer, "at": now()})
