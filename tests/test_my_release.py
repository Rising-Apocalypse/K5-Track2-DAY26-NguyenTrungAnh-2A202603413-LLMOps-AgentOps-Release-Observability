"""CP4: audit completeness, paused releases and override validation."""

import json

import pytest

from lab.release import AUDIT_FIELDS, decide_and_record
from test_public import FakeBundle, FakeRegistry


def run_release_case(tmp_path, policy, decision, override=None):
    registry = FakeRegistry()
    audit = tmp_path / "audit.jsonl"
    record = decide_and_record(
        release_id="rel-boundary", gate_result={"decision": decision}, candidate=FakeBundle(),
        baseline_entry=registry.by_label(), registry=registry, audit_path=audit,
        policy=policy, dataset_version="ds-test", evidence={"gate": "gate.json"},
        actor="tester", override=override)
    return registry, record, audit


@pytest.mark.parametrize("decision,action,production", [
    ("PASS", "promoted", 2), ("FAIL", "blocked", 1), ("INCONCLUSIVE", "paused", 1)])
def test_release_audit_matches_action(tmp_path, policy, decision, action, production):
    registry, record, path = run_release_case(tmp_path, policy, decision)
    assert set(record) == set(AUDIT_FIELDS)
    assert record["action"] == action
    assert record["production_version_after"] == registry.labels["production"] == production
    assert record["release_id"] == "rel-boundary"
    assert record["baseline_version"] == 1 and record["candidate_version"] == 2
    assert record["evidence"] == {"gate": "gate.json"}
    assert record["override"] is None
    assert [json.loads(line) for line in path.read_text().splitlines()] == [record]


@pytest.mark.parametrize("decision", ["FAIL", "INCONCLUSIVE"])
def test_release_valid_override_is_audited(tmp_path, policy, decision):
    override = {"name": "emergency-promotion-v1", "reason": "Urgent recovery", "ticket": "INC-42"}
    registry, record, path = run_release_case(tmp_path, policy, decision, override)
    assert record["action"] == "override-promoted"
    assert registry.labels["production"] == 2
    assert record["override"] == override
    assert len(path.read_text().splitlines()) == 1


@pytest.mark.parametrize("change", [{"name": "unknown"}, {"reason": "  "},
    {"ticket": "\t"}, {"reason": None}, {"ticket": 42}])
@pytest.mark.parametrize("decision", ["PASS", "FAIL", "INCONCLUSIVE"])
def test_release_invalid_override_never_promotes_or_audits(tmp_path, policy, change, decision):
    registry = FakeRegistry()
    path = tmp_path / "audit.jsonl"
    override = {"name": "emergency-promotion-v1", "reason": "Urgent recovery", "ticket": "INC-42", **change}
    with pytest.raises(ValueError):
        decide_and_record(release_id="rel-invalid", gate_result={"decision": decision},
            candidate=FakeBundle(), baseline_entry=registry.by_label(), registry=registry,
            audit_path=path, policy=policy, dataset_version="ds-test", evidence={}, actor="tester",
            override=override)
    assert registry.labels["production"] == 1
    assert not path.exists()
