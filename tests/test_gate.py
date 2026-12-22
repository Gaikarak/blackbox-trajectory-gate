import pathlib
import sys
import pytest

from evalgate.cli import main, run_one
from evalgate.compare import compare
from evalgate.trajectory import load

ROOT = pathlib.Path(__file__).resolve().parents[1]
GOLD = load(ROOT / "golden" / "trajectories.jsonl")
sys.path.insert(0, str(ROOT / "tests"))
import variants


def grade(fn, kind=None):
    return [compare(g, run_one(fn, g.id, g.task)) for g in GOLD if kind is None or g.task["kind"] == kind]


def test_golden_set_has_100_and_covers_all_kinds():
    assert len(GOLD) == 100 and {g.task["kind"] for g in GOLD} == {
        "math",
        "customer_info",
        "order_status",
        "refund",
    }
    assert (
        sum(1 for g in GOLD if any(c.tool == "issue_refund" for c in g.calls)) > 5
    )  # both refund branches exist
    assert (
        sum(
            1
            for g in GOLD
            if g.task["kind"] == "refund" and not any(c.tool == "issue_refund" for c in g.calls)
        )
        > 5
    )


def test_reference_agent_passes_itself():
    assert all(
        v.passed and v.similarity == 1.0
        for v in grade(__import__("evalgate.ref_agent", fromlist=["agent"]).agent)
    )


def test_benign_parallel_reorder_is_not_a_regression():
    assert all(v.passed for v in grade(variants.benign_reorder, "refund"))


@pytest.mark.parametrize(
    "fn,kind,needle",
    [
        (variants.skips_policy_check, "refund", "without prior 'check_policy'"),
        (variants.dithers, "order_status", "step budget exceeded"),
        (variants.wrong_amount, "refund", "side-effect calls differ"),
        (variants.crashes_on_math, "math", "final answer changed"),
        (variants.right_answer_wrong_path, "math", "expected tools never called"),
    ],
)
def test_regressions_are_caught(fn, kind, needle):
    vs = [v for v in grade(fn, kind)]
    failing = [v for v in vs if not v.passed]
    assert failing, f"{fn.__name__} slipped through"
    assert any(needle in h for v in failing for h in v.hard), [v.hard for v in failing][:2]


def test_cli_exit_codes_and_report(tmp_path):
    rep = tmp_path / "r.md"
    assert main(["replay", "--agent", "evalgate.ref_agent:agent", "--report", str(rep)]) == 0
    assert "PASS" in rep.read_text()
    assert main(["replay", "--agent", "variants:skips_policy_check", "--report", str(rep)]) == 1
    txt = rep.read_text()
    assert "FAIL" in txt and "check_policy" in txt


def test_side_effect_message_shows_the_differing_arguments():
    from evalgate.compare import compare
    from evalgate.trajectory import Call, Trajectory

    gold = Trajectory("x", "t", [Call("issue_refund", {"order_id": "O1", "amount": 15}, 0)], "ok")
    got = Trajectory("x", "t", [Call("issue_refund", {"order_id": "O1", "amount": 30}, 0)], "ok")
    msg = " ".join(compare(gold, got).hard)
    assert "amount=15" in msg and "amount=30" in msg
