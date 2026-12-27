"""LangGraph wiring: calling -> detail -> human handoff per visit, then the decision agent."""
from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

from . import agents, scheduler


class State(TypedDict, total=False):
    visits: list
    index: int
    current: dict
    results: list
    schedule: list
    human_queue: list


def build(data, store, interactive=False, review=False):
    def call_node(state):
        visit = state["visits"][state["index"]]
        base = {k: visit[k] for k in ("visit_id", "customer_id", "name", "slot", "case")}
        current = {**base, "transcript": [], "details": {}, "flags": [], "faq": []}
        if store.is_blocked(visit["customer_id"]):
            current.update(outcome="skipped", responses=["skipped_do_not_call"], details={"do_not_call": True})
        else:
            if interactive:
                print(f"\n--- Calling {visit['name']} ({visit['visit_id']}) ---")
            phone = agents.Phone(visit, current["transcript"], interactive)
            current.update(agents.call_agent(phone))
            current["_left"] = {"keys": phone.keys, "replies": phone.replies}
        return {"current": current}

    def detail_node(state):
        current = dict(state["current"])
        visit = {**state["visits"][state["index"]], **current.pop("_left")}
        phone = agents.Phone(visit, current["transcript"], interactive)
        current.update(agents.detail_agent(phone, current["outcome"]))
        return {"current": current}

    def handoff_node(state):
        priority, reason = scheduler.human_reason(state["current"])
        current = {**state["current"], "needs_human": True, "handoff_reason": reason}
        store.handoff(current, priority, reason)  # immediate, so urgent cases do not wait for the batch
        return {"current": current}

    def save_node(state):
        current = dict(state["current"])
        current.pop("_left", None)
        store.save_call(current)
        return {"results": state["results"] + [current], "index": state["index"] + 1}

    def decision_node(state):
        results = [dict(r) for r in state["results"]]
        schedule, queue = scheduler.build_schedule(results, data["slots"], data["technicians"], data["waiting_list"])
        store.save_decisions(results, schedule, queue)
        return {"schedule": schedule, "human_queue": queue, "results": results}

    def review_node(state):
        if review and state["human_queue"]:
            answer = interrupt({"human_queue": state["human_queue"]})  # graph pauses here
            store.log_review(answer)
        return {}

    def after_call(state):
        outcome = state["current"]["outcome"]
        if outcome in ("confirmed", "reschedule"):
            return "detail"
        return "handoff" if scheduler.human_reason(state["current"]) else "save"

    def after_detail(state):
        return "handoff" if scheduler.human_reason(state["current"]) else "save"

    def after_save(state):
        return "call" if state["index"] < len(state["visits"]) else "decide"

    g = StateGraph(State)
    for name, node in [("call", call_node), ("detail", detail_node), ("handoff", handoff_node),
                       ("save", save_node), ("decide", decision_node), ("review", review_node)]:
        g.add_node(name, node)
    g.add_edge(START, "call")
    g.add_conditional_edges("call", after_call, ["detail", "handoff", "save"])
    g.add_conditional_edges("detail", after_detail, ["handoff", "save"])
    g.add_edge("handoff", "save")
    g.add_conditional_edges("save", after_save, ["call", "decide"])
    g.add_edge("decide", "review")
    g.add_edge("review", END)
    return g.compile(checkpointer=InMemorySaver())
