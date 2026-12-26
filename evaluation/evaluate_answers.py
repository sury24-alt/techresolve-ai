"""Runs realistic conversations through the whole helpdesk workflow with the real LLM.

Needs GROQ_API_KEY and the database with the knowledge base loaded. The free Groq plan is
rate limited, so this takes several minutes. Run from the repo root:
    python evaluation/evaluate_answers.py
    python evaluation/evaluate_answers.py 3 6    # only the third and sixth scenario
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from sqlalchemy.orm import Session  # noqa: E402

from app.config import settings  # noqa: E402
from app.database.session import engine  # noqa: E402
from app.llm.client import LLMError  # noqa: E402
from app.schemas.chat import AssistantReply, Message  # noqa: E402
from app.workflows.graph import run  # noqa: E402


def find_problem(scenario: dict, response: AssistantReply) -> str | None:
    """Compare the response with what the scenario expects."""
    if response.outcome not in scenario["outcomes"]:
        return f"expected {' or '.join(scenario['outcomes'])}"
    if "documents" in scenario:
        cited = [source.document_id for source in response.sources]
        if not set(cited).intersection(scenario["documents"]):
            return f"expected a citation of {' or '.join(scenario['documents'])}, got {cited}"
    if "team" in scenario and response.ticket_draft.team != scenario["team"]:
        return f"expected team {scenario['team']}, got {response.ticket_draft.team}"
    return None


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("numbers", nargs="*", type=int, help="scenarios to run, default all")
    numbers = parser.parse_args().numbers

    # Wait for the rate limit instead of failing.
    settings.groq_max_retries = 10
    scenarios = json.loads((ROOT / "evaluation" / "scenarios.json").read_text("utf-8"))
    if numbers:
        scenarios = [scenarios[number - 1] for number in numbers]
    passed = 0

    with Session(engine) as session:
        for scenario in scenarios:
            messages = [
                Message(role="assistant" if index % 2 else "user", content=text)
                for index, text in enumerate(scenario["messages"])
            ]
            print(f"\n## {messages[-1].content}\n")
            try:
                response = run(session, messages)
            except LLMError as error:
                print(f"FAIL: {error} ({error.__cause__})")
                continue

            problem = find_problem(scenario, response)
            passed += problem is None
            print(f"{'PASS' if problem is None else 'FAIL: ' + problem}: {response.outcome}\n")
            print(response.message)
            for number, step in enumerate(response.steps, 1):
                print(f"{number}. {step.text} [{step.document_id}]")
            if response.ticket_draft:
                print(f"Ticket: {response.ticket_draft.model_dump_json()}")

    print(f"\n{passed} of {len(scenarios)} scenarios passed")
    if passed < len(scenarios):
        sys.exit(1)


if __name__ == "__main__":
    main()
