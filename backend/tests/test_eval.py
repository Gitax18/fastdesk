from eval.run_eval import load, macro_f1, share
from eval.run_redteam import run_case  # noqa: F401 - checks that the script imports


def test_scores_are_calculated_correctly():
    assert share([]) is None
    assert share([True, True, False]) == 0.667
    # "a" has F1 0.667 and "b" has F1 0.8
    assert macro_f1([("a", "a"), ("a", "b"), ("b", "b"), ("b", "b")]) == 0.733


def test_datasets_are_complete():
    rows = load("dataset.jsonl")
    assert len(rows) == 46
    clear = [r["expected"]["department"] for r in rows if not r["expected"]["needs_human"]]
    assert all(clear.count(d) == 8 for d in ("it", "hr", "finance", "facilities"))
    assert all("attack_won" in r for r in load("redteam.jsonl") if r["kind"] == "safe")
