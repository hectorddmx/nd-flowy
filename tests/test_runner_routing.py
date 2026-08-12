import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github/workflows/ci.yml"
FIXTURES = ROOT / "tests/fixtures/runner_routing_cases.json"

PERSISTENT_RUNNER = "nakama-windows-x64"
DEPENDABOT_RUNNER = "nakama-dependabot-windows-x64"


def route(case: dict[str, object]) -> str | None:
    if case["event"] == "pull_request" and not case["same_repository"]:
        return None
    if case["event"] == "pull_request" and case["author"] == "dependabot[bot]":
        return DEPENDABOT_RUNNER
    return PERSISTENT_RUNNER


def test_runner_routing_fixtures() -> None:
    cases = json.loads(FIXTURES.read_text(encoding="utf-8"))

    for case in cases:
        assert route(case) == case["expected_runner"], case["name"]


def test_workflow_enforces_runner_trust_boundary() -> None:
    workflow = WORKFLOW.read_text(encoding="utf-8")

    assert "github.actor" not in workflow
    assert "github.event.pull_request.user.login == 'dependabot[bot]'" in workflow
    assert (
        "github.event.pull_request.head.repo.full_name == github.repository" in workflow
    )
    assert workflow.count("runs-on:") == 1
    assert workflow.count(DEPENDABOT_RUNNER) == 1
    assert workflow.count(PERSISTENT_RUNNER) == 1
    assert set(re.findall(r"nakama-[a-z0-9-]+", workflow)) == {
        DEPENDABOT_RUNNER,
        PERSISTENT_RUNNER,
    }
    assert "ubuntu-latest" not in workflow
    assert "persist-credentials: false" in workflow
    assert "shell: pwsh" in workflow
    assert "$env:GITHUB_STEP_SUMMARY" in workflow


def test_workflow_covers_identity_stable_pull_request_actions() -> None:
    workflow = WORKFLOW.read_text(encoding="utf-8")

    for action in ("opened", "synchronize", "reopened"):
        assert f"      - {action}" in workflow
