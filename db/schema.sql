CREATE TABLE IF NOT EXISTS customers (
  customer_id TEXT PRIMARY KEY, name TEXT NOT NULL, phone TEXT NOT NULL,
  do_not_call BOOLEAN NOT NULL DEFAULT FALSE);
CREATE TABLE IF NOT EXISTS technicians (technician_id TEXT PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS visits (
  visit_id TEXT PRIMARY KEY, customer_id TEXT NOT NULL REFERENCES customers,
  visit_date DATE NOT NULL, slot TEXT NOT NULL, appliance TEXT);
CREATE TABLE IF NOT EXISTS waiting_list (
  waitlist_id TEXT PRIMARY KEY, customer_id TEXT NOT NULL REFERENCES customers,
  preferred_slot TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS call_responses (
  id SERIAL PRIMARY KEY, visit_id TEXT NOT NULL REFERENCES visits,
  attempt INT NOT NULL, response TEXT NOT NULL, outcome TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now());
CREATE TABLE IF NOT EXISTS final_schedule (
  id SERIAL PRIMARY KEY, visit_date DATE NOT NULL, slot TEXT NOT NULL,
  technician_id TEXT NOT NULL REFERENCES technicians,
  visit_id TEXT REFERENCES visits, waitlist_id TEXT REFERENCES waiting_list,
  status TEXT NOT NULL, reason TEXT NOT NULL,
  CONSTRAINT one_job_per_technician_slot UNIQUE (visit_date, slot, technician_id),
  UNIQUE (visit_date, visit_id), UNIQUE (visit_date, waitlist_id),
  CHECK (num_nonnulls(visit_id, waitlist_id) = 1));
