"""Decision agent. Deliberately plain rules: scheduling must be repeatable and explainable."""


def human_reason(r: dict):
    """(priority, reason) if a person must look at this case, else None."""
    d = r.get("details", {})
    if d.get("urgent"):
        return 1, "Safety risk reported; call back now."
    if d.get("do_not_call"):
        return 2, "Customer opted out of calls; confirm visit status by another channel."
    if d.get("not_available"):
        return 2, "Customer said they will not be home; slot released."
    if "extraction_failed" in r.get("flags", []):
        return 2, "The reply could not be processed; details need checking."
    if r["outcome"] == "no_answer":
        return 3, "No answer after 2 attempts; slot held."
    if r["outcome"] == "wrong_key":
        return 3, "Three invalid keys; choice unknown, slot held."
    if d.get("preferred_day") == "later":
        return 3, "Wants another day; tomorrow's slot released."
    if r["outcome"] == "reschedule" and (d.get("time_certainty") != "clear" or not d.get("preferred_slot")):
        return 3, "New time is unclear; original slot held."
    if "unanswered_question" in r.get("flags", []):
        return 4, "Question is not in the FAQ; call back with an answer."
    return None


def releases_slot(r):
    d = r.get("details", {})
    return r["outcome"] == "cancelled" or bool(d.get("not_available")) or d.get("preferred_day") == "later"


def build_schedule(results, slots, technicians, waiting_list):
    grid = {(s, t["technician_id"]): None for s in slots for t in technicians}
    rows, notes, freed, moves = {}, {}, [], []

    def free_tech(slot):
        return next((t for (s, t), v in grid.items() if s == slot and v is None), None)

    def book(slot, who, status, reason):
        tech = free_tech(slot)
        if tech is None:
            return False
        grid[(slot, tech)] = who
        rows[who] = {"ref": who, "slot": slot, "technician_id": tech, "status": status, "reason": reason}
        return True

    for r in results:  # 1. keep, release or hold every original booking
        vid, slot, d = r["visit_id"], r["slot"], r.get("details", {})
        human = human_reason(r)
        if releases_slot(r):
            freed.append(slot)
            notes[vid] = human[1] if human else "Cancelled by customer; slot released."
            continue
        wants_move = (r["outcome"] == "reschedule" and d.get("time_certainty") == "clear"
                      and d.get("preferred_slot") not in (None, slot))
        if wants_move and (not human or human[0] == 4):
            moves.append(r)
        status = "pending_human" if human else "confirmed"
        reason = human[1] if human else "Confirmed by customer."
        if not book(slot, vid, status, reason):
            notes[vid] = "No technician free in the booked slot."

    for r in moves:  # 2. reschedules, after all original bookings are placed
        vid, new = r["visit_id"], r["details"]["preferred_slot"]
        old = rows.get(vid)
        if free_tech(new):
            if old:
                grid[(old["slot"], old["technician_id"])] = None
                freed.append(old["slot"])
            book(new, vid, "confirmed", f"Moved to {new} at customer's request.")
        else:
            options = [s for s in slots if free_tech(s)]
            old.update(status="pending_human",
                       reason=f"Requested {new} is full; {r['slot']} held, free: {', '.join(options)}.")

    waiting = list(waiting_list)  # 3. offer freed slots in waiting-list order
    for slot in freed:
        person = next((w for w in waiting if w["preferred_slot"] in (slot, "any") and not w.get("do_not_call")), None)
        if person and book(slot, person["waitlist_id"], "offered",
                           f"First eligible on waiting list for freed {slot}; needs confirmation."):
            waiting.remove(person)

    queue = []
    for r in results:
        human = human_reason(r)
        row = rows.get(r["visit_id"])
        if row and row["status"] == "pending_human" and not human:
            human = (3, row["reason"])
        if human:
            queue.append({"ref": r["visit_id"], "priority": human[0],
                          "reason": row["reason"] if row else human[1]})
        r["decision"] = row["reason"] if row else notes.get(r["visit_id"], "Not scheduled.")
    return list(rows.values()), sorted(queue, key=lambda q: q["priority"])
