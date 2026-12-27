from typing import Literal, Optional
from pydantic import BaseModel, Field

Slot = Literal["09-11", "11-13", "14-16", "16-18"]


class Details(BaseModel):
    """Structured facts from one customer reply."""
    language: Literal["hi", "en"] = "en"
    appliance_problem: Optional[str] = Field(None, description="Fault, in English")
    landmark: Optional[str] = Field(None, description="Address landmark, in English")
    preferred_slot: Optional[Slot] = None
    preferred_day: Optional[Literal["tomorrow", "later"]] = None
    time_certainty: Literal["clear", "vague", "none"] = "none"
    not_available: bool = Field(False, description="Customer will not be home")
    urgent: bool = Field(False, description="Fire, smoke, burning, shock or gas smell")
    do_not_call: bool = False
    question: Optional[str] = Field(None, description="Customer question, in English")


class Answer(BaseModel):
    answerable: bool = Field(description="True only if the context states the answer")
    answer: str = ""
