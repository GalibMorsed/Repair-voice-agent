"""Safety rules that must not depend on a model being right or even reachable."""
import re

RULES = {
    "urgent": r"burn|smoke|spark|fire\b|electric shock|gas (smell|leak)|जल\S* (की )?(बदबू|गंध)|धुआ|करंट|jalne|dhuan",
    "do_not_call": r"(do not|don't|dont|never|stop) call|call (mat|band)|कॉल (मत|बंद)",
    "not_available": r"(will not|won't|wont|cannot|can't) be (at )?home|not be home|घर पर नहीं|ghar (pe|par) nahi",
}


def check(text: str) -> dict:
    return {name: True for name, pattern in RULES.items() if re.search(pattern, text, re.I)}
