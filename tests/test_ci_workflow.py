from pathlib import Path

import pytest

WORKFLOW = Path(__file__).resolve().parents[1] / ".github/workflows/ci.yml"


@pytest.mark.parametrize(("name", "prerequisite"), [
    ("Check offline research entry points", "windows_install"),
    ("Run scoped Windows research regressions", "windows_install"),
    ("Check opt-in numerical reference independently of legacy failures", "windows_install"),
    ("Check opt-in numerical reference independently of legacy failures", "quality_install"),
    ("Run Ruff", "quality_install"),
    ("Run mypy", "quality_install"),
    ("Verify project governance", "quality_install"),
    ("Build research package", "quality_install"),
    ("Install research package in isolated target", "build_research_wheel"),
    ("Smoke test installed research package outside checkout", "install_research_wheel"),
])
def test_ci_checks_override_default_success_with_explicit_prerequisite(name, prerequisite):
    workflow = WORKFLOW.read_text(encoding="utf-8")
    guard = "${{ !cancelled() && steps." + prerequisite + ".outcome == 'success' }}"
    assert f"      - name: {name}\n        if: {guard}\n" in workflow


@pytest.mark.parametrize(("name", "step_id"), [
    ("Install Windows research and test dependencies", "windows_install"),
    ("Install project", "quality_install"),
])
def test_ci_dependency_installations_have_explicit_ids(name, step_id):
    workflow = WORKFLOW.read_text(encoding="utf-8")
    assert f"      - name: {name}\n        id: {step_id}\n" in workflow


@pytest.mark.parametrize("step_id", ["build_research_wheel", "install_research_wheel"])
def test_ci_wheel_prerequisites_are_declared_once(step_id):
    workflow = WORKFLOW.read_text(encoding="utf-8")
    assert workflow.count(f"        id: {step_id}\n") == 1


def test_ci_keeps_failed_tests_failing_and_preserves_all_required_checks():
    workflow = WORKFLOW.read_text(encoding="utf-8")
    assert "continue-on-error" not in workflow
    assert "|| true" not in workflow
    assert "      - name: Run tests\n        run: pytest\n" in workflow
    for command in ("run: ruff check .", "run: mypy src scripts",
                    "run: python scripts/check_project_governance.py",
                    "python -m pip wheel --no-deps", "python -m pip install --no-deps --target",
                    "tests/test_equity_period_changes.py", "tests/test_ci_workflow.py"):
        assert command in workflow
    assert "contents: read" in workflow
    assert "runs-on: windows-2025" in workflow
    assert "runs-on: ubuntu-24.04" in workflow
