"""Calling agent and detail agent. The customer is simulated from scripted keys/replies."""
from . import guardrails, llm, rag

MENU = "Press 1 to confirm tomorrow's visit, 2 to cancel, 3 to reschedule."
MESSAGES = {"1": "Thank you, your visit is confirmed. A few quick questions.",
            "2": "Your visit is cancelled. You can book again any time.",
            "3": "Sure. Let us find a better time."}
ASK = {"appliance_problem": "What is the problem with the appliance?",
       "landmark": "Which landmark is near your address?",
       "preferred_slot": "Which time suits you: 09-11, 11-13, 14-16 or 16-18?"}


class Phone:
    """Text simulation. interactive=True reads keys and replies from the terminal."""

    def __init__(self, visit, transcript, interactive=False):
        self.keys, self.replies = list(visit["keys"]), list(visit["replies"])
        self.transcript, self.interactive = transcript, interactive

    def say(self, text):
        self.transcript.append({"speaker": "agent", "text": text})
        if self.interactive:
            print("Agent:", text)

    def _hear(self, queue, prompt):
        if self.interactive:
            value = input(prompt).strip() or None
        else:
            value = queue.pop(0) if queue else None
        self.transcript.append({"speaker": "customer", "text": value})
        return value

    def key(self):
        return self._hear(self.keys, "Key (Enter = no answer): ")

    def reply(self):
        return self._hear(self.replies, "You: ")


def call_agent(phone: Phone) -> dict:
    """Returns every response received and the outcome."""
    responses, silent, wrong = [], 0, 0
    while silent < 2 and wrong < 3:
        phone.say(MENU)
        key = phone.key()
        responses.append(key or "no_answer")
        if key in MESSAGES:
            phone.say(MESSAGES[key])
            outcome = {"1": "confirmed", "2": "cancelled", "3": "reschedule"}[key]
            return {"outcome": outcome, "responses": responses}
        if key is None:
            silent += 1
        else:
            wrong += 1
            phone.say("Sorry, that is not a valid key.")
    return {"outcome": "no_answer" if silent >= 2 else "wrong_key", "responses": responses}


def detail_agent(phone: Phone, outcome: str) -> dict:
    details, flags, faq, asked = {}, [], [], 0
    phone.say("Tell me the appliance problem, a landmark and your preferred time. "
              "आप हिंदी या English में बता सकते हैं।")
    while (reply := phone.reply()) is not None:
        rules = guardrails.check(reply)  # runs first, so it survives a model outage
        try:
            new = llm.extract(reply).model_dump()
        except Exception as error:  # model down or bad output: never guess
            flags.append("extraction_failed")
            details.update(rules)
            details["error"] = f"{type(error).__name__}: {error}"
            break
        new.update(rules)
        question = new.pop("question")
        for k, v in new.items():
            if v not in (None, False, "none"):
                details[k] = v
        if question:
            try:
                text, known = rag.ask(question)
            except Exception:
                text, known = rag.UNKNOWN, False
            phone.say(text)
            faq.append({"question": question, "answer": text, "known": known})
            if not known:
                flags.append("unanswered_question")
        if details.get("do_not_call") or details.get("not_available") or details.get("urgent"):
            break
        wanted = ["appliance_problem", "landmark"] + (["preferred_slot"] if outcome == "reschedule" else [])
        missing = [f for f in wanted if not details.get(f)]
        if not missing or asked >= 2:
            break
        asked += 1
        phone.say(ASK[missing[0]])
    if details.get("urgent"):
        phone.say("Please switch off the appliance and unplug it if safe. A person will call you now.")
    if details.get("do_not_call"):
        phone.say("Understood. We will not call you again.")
    if details.get("not_available"):
        phone.say("Noted. We will not send a technician until a person has checked with you.")
    return {"details": details, "flags": flags, "faq": faq}
