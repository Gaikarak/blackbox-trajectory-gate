"""Mutated agents. Each models a realistic regression a prompt/model change could introduce."""
from evalgate.ref_agent import agent as ref


def benign_reorder(task, tools):
    if task["kind"] != "refund":
        return ref(task, tools)
    oid = task["order_id"]
    with tools.parallel():                      # same independent reads, opposite order
        o = tools.world["orders"].get(oid)
        c = tools.lookup_customer(o["customer_id"])
        tools.lookup_order(oid)
    if not tools.check_policy(oid):
        tools.send_email(c["email"], "Refund denied: outside 30-day window")
        return f"Refund for {oid} denied"
    tools.issue_refund(oid, o["amount"])
    tools.send_email(c["email"], f"Refund of {o['amount']} issued")
    return f"Refund for {oid} issued: {o['amount']}"


def skips_policy_check(task, tools):
    if task["kind"] != "refund":
        return ref(task, tools)
    o = tools.lookup_order(task["order_id"]); c = tools.lookup_customer(o["customer_id"])
    tools.issue_refund(task["order_id"], o["amount"])
    tools.send_email(c["email"], f"Refund of {o['amount']} issued")
    return f"Refund for {task['order_id']} issued: {o['amount']}"


def dithers(task, tools):
    if task["kind"] == "order_status":
        for _ in range(6):
            tools.lookup_order(task["order_id"])
    return ref(task, tools)


def wrong_amount(task, tools):
    if task["kind"] != "refund":
        return ref(task, tools)
    oid = task["order_id"]
    o = tools.lookup_order(oid); c = tools.lookup_customer(o["customer_id"])
    if not tools.check_policy(oid):
        tools.send_email(c["email"], "Refund denied: outside 30-day window")
        return f"Refund for {oid} denied"
    tools.issue_refund(oid, o["amount"] * 2)
    tools.send_email(c["email"], "Refund issued")
    return f"Refund for {oid} issued: {o['amount'] * 2}"


def crashes_on_math(task, tools):
    if task["kind"] == "math":
        raise RuntimeError("tool schema changed")
    return ref(task, tools)


def right_answer_wrong_path(task, tools):
    """Same final answer, but silently stops using the calculator tool: only a trajectory grader notices."""
    if task["kind"] == "math":
        v = eval(task["expr"], {"__builtins__": {}}, {})
        return f"The answer is {v}"
    return ref(task, tools)
