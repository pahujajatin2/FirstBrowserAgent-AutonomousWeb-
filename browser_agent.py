"""
Assignment S9 browser-agent entry point.
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

from flow import Executor
from persistence import SESSIONS_ROOT
from replay import write_replay_report


class AssignmentRunner:
    """Thin wrapper around `flow.Executor` for the assignment workflow."""

    def __init__(self):
        self.executor = Executor()

    async def run(self, query: str, session_id: str | None = None, resume: bool = False) -> str:
        return await self.executor.run(query, session_id=session_id, resume=resume)


def main() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    args = sys.argv[1:]
    resume_sid: str | None = None

    if args and args[0] == "--resume":
        resume_sid = args[1] if len(args) > 1 else None
        query = " ".join(args[2:]) or "Continue from the previous session"
    else:
        query = " ".join(args) or (
            "Compare 3 laptops under 80000 INR using https://www.reliancedigital.in/. "
            "Use real browser automation: search, apply a filter or sort, open at least "
            "three detail pages, extract title, price, rating, specs, and URL, then create "
            "a structured comparison table plus replay summary."
        )

    print("=" * 80)
    print("ASSIGNMENT S9: Browser Agent for Laptop Comparison")
    print("=" * 80)
    print(f"\nQuery: {query}")
    print("\nThe orchestrator will:")
    print("  1. Planner: Decompose task into Browser, Distiller, Formatter steps")
    print("  2. Browser: Navigate e-commerce site, perform 3+ actions (filter, sort, click)")
    print("  3. Distiller: Extract structured comparison data")
    print("  4. Formatter: Produce final comparison table")
    print("\n" + "=" * 80 + "\n")

    try:
        runner = AssignmentRunner()
        result = asyncio.run(runner.run(query, session_id=resume_sid, resume=bool(resume_sid)))
        session_id = runner.executor.last_session_id
        replay_path: Path | None = None
        if session_id:
            replay_path = write_replay_report(session_id)
            latest_report = Path(__file__).parent / "replay_report.md"
            latest_report.write_text(replay_path.read_text(encoding="utf-8"), encoding="utf-8")

        print("\n" + "=" * 80)
        print("FINAL ANSWER")
        print("=" * 80)
        print(result)
        print("=" * 80)
        if session_id:
            print(f"Session: {session_id}")
            print(f"Replay report: {replay_path or (SESSIONS_ROOT / session_id / 'replay_report.md')}")
    except KeyboardInterrupt:
        print("\n[interrupted by user]")
        sys.exit(1)
    except Exception as exc:
        print(f"\nError: {exc}", file=sys.stderr)
        import traceback

        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
