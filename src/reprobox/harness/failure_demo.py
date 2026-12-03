"""Step 7 mid-task failure demonstration and policy trace capture."""

from __future__ import annotations

import json
import logging
from datetime import UTC, datetime
from typing import Any

from reprobox.constants import FAULT_STEP
from reprobox.harness.reports import build_failure_policy_json
from reprobox.ledger.repository import LedgerRepository
from reprobox.pipeline.orchestrator import run_pipeline
from reprobox.sandbox.naming import new_sandbox_name
from reprobox.sandbox.provider import ComputerProvider
from reprobox.settings import settings

logger = logging.getLogger(__name__)


def run_failure_demo(
    provider: ComputerProvider | None = None,
    case_id: str = "dev-001",
) -> None:
    """Execute dev case with Step 7 fault injection and generate evidence."""
    run_id = f"run-failure-{new_sandbox_name()[4:]}"
    sandbox_name = new_sandbox_name()
    repo = LedgerRepository(settings.harness_database_url)

    trace_file = settings.reports_dir / "failure_trace.jsonl"
    trace_file.parent.mkdir(parents=True, exist_ok=True)

    logger.info("Executing Step 7 failure demonstration on case %s...", case_id)
    run_pipeline(
        run_id=run_id,
        sandbox_name=sandbox_name,
        case_id=case_id,
        fault_step=FAULT_STEP,
        provider=provider,
        repository=repo,
    )

    events = repo.list_events(run_id)
    run_rec = repo.get_run(run_id)
    cid = run_rec.computer_id if run_rec else ""

    with trace_file.open("w", encoding="utf-8") as f:
        for ev in events:
            record: dict[str, Any] = {
                "ts": ev.ts.isoformat() if ev.ts else datetime.now(UTC).isoformat(),
                "run_id": run_id,
                "sandbox_name": sandbox_name,
                "computer_id": cid,
                "event": ev.event,
            }
            if ev.payload:
                for key in (
                    "step",
                    "policy",
                    "method",
                    "attempt",
                    "seconds",
                    "resume_ready_s",
                    "integrity_ok",
                    "from_policy",
                    "to_policy",
                    "error",
                    "reason",
                ):
                    if key in ev.payload:
                        record[key] = ev.payload[key]

            f.write(json.dumps(record) + "\n")

    logger.info("Wrote failure trace to %s", trace_file)
    build_failure_policy_json()
