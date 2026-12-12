"""CP3: thiếu bằng chứng, ngưỡng biên và regression tương đối."""

import pytest

from lab.gate import QUALITY_CHECKS, REQUIRED_METRICS, decide


@pytest.mark.parametrize("side", ["baseline", "candidate"])
@pytest.mark.parametrize("key", REQUIRED_METRICS)
@pytest.mark.parametrize("missing", [True, False])
def test_gate_missing_evidence_takes_precedence(policy, metrics, side, key, missing):
    pair = {"baseline": metrics(), "candidate": metrics(json_valid_rate=0.0)}
    if missing:
        pair[side].pop(key)
    else:
        pair[side][key] = None
    result = decide(**pair, policy=policy)
    assert result["decision"] == "INCONCLUSIVE"
    assert result["checks"] == []
    assert any(side in reason and key in reason for reason in result["reasons"])


@pytest.mark.parametrize("side", ["baseline", "candidate"])
@pytest.mark.parametrize("change", [{"n": 14}, {"judge_coverage": 0.89}])
def test_gate_insufficient_sample_or_coverage(policy, metrics, side, change):
    pair = {"baseline": metrics(), "candidate": metrics()}
    pair[side].update(change)
    assert decide(**pair, policy=policy)["decision"] == "INCONCLUSIVE"


@pytest.mark.parametrize("key", ["p95_latency_ms", "cost_per_item_usd"])
@pytest.mark.parametrize("value", [0, -1])
def test_gate_rejects_nonpositive_denominator(policy, metrics, key, value):
    assert decide(metrics(**{key: value}), metrics(), policy)["decision"] == "INCONCLUSIVE"


def test_gate_accepts_exact_boundaries(policy, metrics):
    result = decide(metrics(n=15, judge_coverage=0.9), metrics(
        n=15, judge_coverage=0.9, json_valid_rate=0.95, tool_error_rate=0.05,
        score=0.78, p95_latency_ms=1300, cost_per_item_usd=0.0002), policy)
    assert result["decision"] == "PASS"
    assert len(result["checks"]) == 5


def test_gate_reports_all_quality_failures(policy, metrics):
    result = decide(metrics(), metrics(json_valid_rate=0.9, tool_error_rate=0.1,
        score=0.77, p95_latency_ms=1400, cost_per_item_usd=0.0003), policy)
    assert result["decision"] == "FAIL"
    assert [c["name"] for c in result["checks"]] == list(QUALITY_CHECKS)
    assert all(not c["ok"] for c in result["checks"])
    assert len(result["reasons"]) == 5


def test_gate_detects_drop_despite_high_score(policy, metrics):
    result = decide(metrics(score=0.99), metrics(score=0.96), policy)
    assert result["decision"] == "FAIL"
    assert [c["name"] for c in result["checks"] if not c["ok"]] == ["score_drop"]
