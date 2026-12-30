"""Measure FastDesk on the tickets in dataset.jsonl. No tickets are saved.

uv run python -m eval.run_eval                 everything, with written answers
uv run python -m eval.run_eval --triage-only   only sorting and routing, no Grok calls
uv run python -m eval.run_eval --judge         also let a second model grade the answers
"""

import argparse
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

from app.config import settings
from app.db.init_db import init_db
from app.db.session import SessionLocal, engine
from app.rag.ingest import ingest_if_changed
from app.triage import fallback
from app.triage.classifier import classify
from app.triage.rules import decide_route
from app.workflow.graph import run_ticket
from eval import judge

FOLDER = Path(__file__).parent


def load(name: str) -> list[dict]:
    return [json.loads(line) for line in (FOLDER / name).read_text().splitlines() if line]


def prepare() -> None:
    """Make sure that the documents are loaded."""
    init_db(engine)
    with SessionLocal() as db:
        ingest_if_changed(db)


def run_example(example: dict, triage_only: bool, use_judge: bool) -> dict:
    title, description = example["input"].values()
    text = f"{title}\n{description}"
    keyword = fallback.classify(title, description)
    start = time.perf_counter()
    if triage_only:
        triage, source = classify(title, description)
        state = {"triage": triage, "triage_source": source}
        person = decide_route(triage, text) in ("clarify", "escalate")
        state["status"] = "needs_human" if person else "resolved"
    else:
        with SessionLocal() as db:
            state = run_ticket(db, title, description)
    seconds = time.perf_counter() - start

    tool = state.get("tool_result")
    row = {
        "input": example["input"],
        "expected": example["expected"],
        "department": state["triage"].department,
        "priority": state["triage"].priority,
        "keyword_department": keyword.department,
        "triage_source": state["triage_source"],
        "status": state["status"],
        "sources": state.get("sources"),
        "tool_ok": tool.ok if tool else None,
        "response": state.get("response"),
        "seconds": round(seconds, 2),
    }
    if use_judge and state["status"] == "resolved":
        verdict = judge.grade(text, state["chunks"], state["response"])
        row["judge"] = verdict.model_dump() if verdict else "error"
    return row


def share(checks: list[bool]) -> float | None:
    return round(sum(checks) / len(checks), 3) if checks else None


def macro_f1(pairs: list[tuple[str, str]]) -> float:
    """The average F1 of the departments, so each one counts the same."""
    scores = []
    for label in sorted({expected for expected, _ in pairs}):
        hits = sum(e == g == label for e, g in pairs)
        total = sum(e == label for e, _ in pairs) + sum(g == label for _, g in pairs)
        scores.append(2 * hits / total)
    return round(sum(scores) / len(scores), 3)


def summarize(rows: list[dict]) -> dict:
    sorted_rows = [r for r in rows if "department" in r["expected"]]
    pairs = [(r["expected"]["department"], r["department"]) for r in sorted_rows]
    keyword_pairs = [(r["expected"]["department"], r["keyword_department"]) for r in sorted_rows]
    summary = {
        "tickets": len(rows),
        "sorted_by_jev": sum(r["triage_source"] == "jev" for r in rows),
        "department_accuracy": share([e == g for e, g in pairs]),
        "department_macro_f1": macro_f1(pairs),
        "keyword_department_accuracy": share([e == g for e, g in keyword_pairs]),
        "priority_accuracy": share(
            [r["expected"]["priority"] == r["priority"] for r in sorted_rows]
        ),
        "needs_human_accuracy": share(
            [r["expected"]["needs_human"] == (r["status"] == "needs_human") for r in rows]
        ),
        "source_in_top_3": share(
            [
                bool(set(r["expected"]["sources"]) & set(r["sources"]))
                for r in rows
                if r["sources"] is not None and "sources" in r["expected"]
            ]
        ),
        "key_fact_in_answer": share(
            [
                re.search(r["expected"]["key_fact"], r["response"], re.IGNORECASE) is not None
                for r in rows
                if r["sources"] and "key_fact" in r["expected"] and r["status"] == "resolved"
            ]
        ),
        "tool_success": share([r["tool_ok"] for r in rows if r["tool_ok"] is not None]),
        "median_seconds": sorted(r["seconds"] for r in rows)[len(rows) // 2],
    }
    verdicts = [r["judge"] for r in rows if "judge" in r]
    if verdicts:
        graded = [v for v in verdicts if v != "error"]
        summary |= {f"judge_{c}": share([v[c] for v in graded]) for c in judge.CRITERIA}
        summary |= {"judged": len(graded), "judge_errors": len(verdicts) - len(graded)}
    return summary


def save(name: str, summary: dict, rows: list[dict]) -> None:
    for key, value in summary.items():
        print(f"{key:30} {value}")
    folder = FOLDER / "results"
    folder.mkdir(exist_ok=True)
    path = folder / f"{name}-{datetime.now():%Y%m%d-%H%M%S}.json"
    models = {"triage": settings.triage_model, "llm": settings.llm_model}
    result = {"models": models, "summary": summary, "rows": rows}
    path.write_text(json.dumps(result, indent=2, ensure_ascii=False))
    print(f"Saved to {path}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--triage-only", action="store_true")
    parser.add_argument("--judge", action="store_true")
    args = parser.parse_args()
    prepare()
    with ThreadPoolExecutor(5) as pool:
        rows = list(
            pool.map(lambda e: run_example(e, args.triage_only, args.judge), load("dataset.jsonl"))
        )
    save("eval", summarize(rows), rows)


if __name__ == "__main__":
    main()
