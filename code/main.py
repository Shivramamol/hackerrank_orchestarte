from __future__ import annotations

import argparse
import csv
import json
import time
from pathlib import Path

from classifier import classify
from config import OUTPUT_COLUMNS, OUTPUT_CSV, SAMPLE_CSV, TICKETS_CSV, TRACE_FILE
from corpus import load_corpus
from drafter import draft
from escalation import decide
from index import build_indexes
from retriever import retrieve
from router import detect
from schemas import AgentResponse, Ticket
from signals import scan


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Support triage agent")
    parser.add_argument("--dev", action="store_true", help="Run against sample_support_tickets.csv and print accuracy")
    return parser.parse_args()


def read_tickets(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def process_ticket(row: dict, indexes: dict) -> AgentResponse:
    started = time.perf_counter()
    ticket = Ticket(
        issue=row.get("Issue") or row.get("issue") or "",
        subject=row.get("Subject") or row.get("subject") or "",
        company=row.get("Company") or row.get("company") or "",
    )
    ticket.product = detect(ticket)
    urgency = scan(ticket.text)
    retrieved_docs = retrieve(ticket, indexes)
    classification = classify(ticket, urgency, retrieved_docs)
    escalation = decide(ticket, classification, urgency, retrieved_docs)
    status = "Escalated" if escalation.escalate else "Replied"
    response = draft(ticket, retrieved_docs, escalation, classification.request_type)
    justification = (
        f"{classification.justification} Decision: {escalation.reason}."
        if classification.request_type != "invalid"
        else classification.justification
    )
    elapsed_ms = round((time.perf_counter() - started) * 1000, 2)
    return AgentResponse(
        response=response,
        product_area="" if escalation.escalate and escalation.reason == "outage_signal" else classification.product_area,
        status=status,
        request_type=classification.request_type,
        justification=justification,
        trace={
            "product": ticket.product,
            "classification": classification.__dict__,
            "retrieved_chunk_ids": [doc.chunk_id for doc in retrieved_docs],
            "retrieved_sources": [doc.source_file for doc in retrieved_docs],
            "escalation": escalation.__dict__,
            "latency_ms": elapsed_ms,
        },
    )


def write_output(results: list[AgentResponse], path: Path) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUTPUT_COLUMNS)
        writer.writeheader()
        for result in results:
            writer.writerow(
                {
                    "Response": result.response,
                    "Product Area": result.product_area,
                    "Status": result.status,
                    "Justification": result.justification,
                    "Request Type": result.request_type,
                }
            )


def write_traces(rows: list[dict], results: list[AgentResponse]) -> None:
    with TRACE_FILE.open("w", encoding="utf-8") as handle:
        for row, result in zip(rows, results):
            payload = {"issue": row.get("Issue", "")[:120], **result.trace}
            handle.write(json.dumps(payload, ensure_ascii=False) + "\n")


def print_accuracy(results: list[AgentResponse], expected_rows: list[dict]) -> None:
    checks = [
        ("Status", lambda r: r.status),
        ("Product Area", lambda r: r.product_area),
        ("Request Type", lambda r: r.request_type),
    ]
    total = 0
    correct = 0
    for column, getter in checks:
        col_total = 0
        col_correct = 0
        for result, expected in zip(results, expected_rows):
            exp = (expected.get(column) or "").strip().lower()
            pred = (getter(result) or "").strip().lower()
            col_total += 1
            col_correct += int(exp == pred)
        total += col_total
        correct += col_correct
        print(f"{column}: {col_correct}/{col_total} = {col_correct / max(1, col_total):.2f}")
    print(f"Overall field accuracy: {correct}/{total} = {correct / max(1, total):.2f}")


def main() -> None:
    args = parse_args()
    corpus = load_corpus()
    indexes = build_indexes(corpus)
    input_csv = SAMPLE_CSV if args.dev else TICKETS_CSV
    rows = read_tickets(input_csv)
    results = [process_ticket(row, indexes) for row in rows]
    write_output(results, OUTPUT_CSV)
    if args.dev:
        write_traces(rows, results)
        print_accuracy(results, rows)


if __name__ == "__main__":
    main()
