import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "delivery_risk", Path(__file__).resolve().parents[1] / "automation/risk_classification.py"
)
risk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(risk)

def test_documentation_only():
    assert risk.classify([{"filename": "README.md", "status": "modified"}]) == "low"

def test_fail_closed():
    for files in ([], None, {}, [{"filename": "README.md"}],
                  [{"filename": "README.md", "status": "renamed"}],
                  [{"filename": ".github/workflows/ci.yml", "status": "modified"}],
                  [{"filename": "skills/heman-dev/SKILL.md", "status": "modified"}],
                  [{"filename": "../README.md", "status": "modified"}]):
        assert risk.classify(files) == "high"

def test_mixed_diff():
    assert risk.classify([{"filename": "README.md", "status": "modified"},
                          {"filename": "app.py", "status": "modified"}]) == "high"
