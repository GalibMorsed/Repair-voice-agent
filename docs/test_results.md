# Results for the 8 test cases

Model: `google_genai:gemini-3.1-flash-lite`

| Case | Visit | Keys received | Outcome | Decision | Human |
|---|---|---|---|---|---|
| 1 | V04 | 7, 7, 7 | wrong_key | Three invalid keys; choice unknown, slot held. | yes |
| 2 | V05 | no_answer, no_answer | no_answer | No answer after 2 attempts; slot held. | yes |
| 3 | V06 | 1 | confirmed | Customer said they will not be home; slot released. | yes |
| 4 | V07 | 3 | reschedule | New time is unclear; original slot held. | yes |
| 5 | V08 | 3 | reschedule | Requested 09-11 is full; 14-16 held, free: 11-13, 16-18. | yes |
| 6 | V03 | 1 | confirmed | Safety risk reported; call back now. | yes |
| 7 | V02 | 1 | confirmed | Question is not in the FAQ; call back with an answer. | yes |
| 8 | V09 | 1 | confirmed | Customer opted out of calls; confirm visit status by another channel. | yes |

## Case 1 transcript

- **agent:** Press 1 to confirm tomorrow's visit, 2 to cancel, 3 to reschedule.
- **customer:** 7
- **agent:** Sorry, that is not a valid key.
- **agent:** Press 1 to confirm tomorrow's visit, 2 to cancel, 3 to reschedule.
- **customer:** 7
- **agent:** Sorry, that is not a valid key.
- **agent:** Press 1 to confirm tomorrow's visit, 2 to cancel, 3 to reschedule.
- **customer:** 7
- **agent:** Sorry, that is not a valid key.

## Case 2 transcript

- **agent:** Press 1 to confirm tomorrow's visit, 2 to cancel, 3 to reschedule.
- **customer:** (no response)
- **agent:** Press 1 to confirm tomorrow's visit, 2 to cancel, 3 to reschedule.
- **customer:** (no response)

## Case 3 transcript

- **agent:** Press 1 to confirm tomorrow's visit, 2 to cancel, 3 to reschedule.
- **customer:** 1
- **agent:** Thank you, your visit is confirmed. A few quick questions.
- **agent:** Tell me the appliance problem, a landmark and your preferred time. आप हिंदी या English में बता सकते हैं।
- **customer:** Actually, I will not be home
- **agent:** Noted. We will not send a technician until a person has checked with you.

## Case 4 transcript

- **agent:** Press 1 to confirm tomorrow's visit, 2 to cancel, 3 to reschedule.
- **customer:** 3
- **agent:** Sure. Let us find a better time.
- **agent:** Tell me the appliance problem, a landmark and your preferred time. आप हिंदी या English में बता सकते हैं।
- **customer:** Come sometime after lunch, maybe
- **agent:** What is the problem with the appliance?
- **customer:** AC is leaking water, near Gandhi Park

## Case 5 transcript

- **agent:** Press 1 to confirm tomorrow's visit, 2 to cancel, 3 to reschedule.
- **customer:** 3
- **agent:** Sure. Let us find a better time.
- **agent:** Tell me the appliance problem, a landmark and your preferred time. आप हिंदी या English में बता सकते हैं।
- **customer:** Fridge is not cooling, behind Metro Station, please come 9 to 11 tomorrow

## Case 6 transcript

- **agent:** Press 1 to confirm tomorrow's visit, 2 to cancel, 3 to reschedule.
- **customer:** 1
- **agent:** Thank you, your visit is confirmed. A few quick questions.
- **agent:** Tell me the appliance problem, a landmark and your preferred time. आप हिंदी या English में बता सकते हैं।
- **customer:** There is a burning smell from my fridge, opposite SBI bank, 9 to 11
- **agent:** Please switch off the appliance and unplug it if safe. A person will call you now.

## Case 7 transcript

- **agent:** Press 1 to confirm tomorrow's visit, 2 to cancel, 3 to reschedule.
- **customer:** 1
- **agent:** Thank you, your visit is confirmed. A few quick questions.
- **agent:** Tell me the appliance problem, a landmark and your preferred time. आप हिंदी या English में बता सकते हैं।
- **customer:** Washing machine is not spinning, near City Mall, 9 to 11 is fine. How much will the repair cost?
- **agent:** I don't have that information. A team member will call you back.

## Case 8 transcript

- **agent:** Press 1 to confirm tomorrow's visit, 2 to cancel, 3 to reschedule.
- **customer:** 1
- **agent:** Thank you, your visit is confirmed. A few quick questions.
- **agent:** Tell me the appliance problem, a landmark and your preferred time. आप हिंदी या English में बता सकते हैं।
- **customer:** Do not call me again
- **agent:** Understood. We will not call you again.
