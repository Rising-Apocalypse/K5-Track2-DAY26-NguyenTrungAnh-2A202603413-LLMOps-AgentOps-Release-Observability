"""B1: keep open tickets on their original cohort through ramps and abort."""

from lab.canary import StickyRouter


def session_in_bucket_range(router, low, high):
    return next(f"ticket-{i}" for i in range(10000) if low <= router.bucket(f"ticket-{i}") < high)


def test_ramp_does_not_move_existing_sessions():
    router = StickyRouter()
    original_canary = session_in_bucket_range(router, 0, 5)
    would_move_at_25 = session_in_bucket_range(router, 5, 25)
    would_move_at_50 = session_in_bucket_range(router, 25, 50)
    router.set_percent(5)
    expected = {original_canary: "canary", would_move_at_25: "stable", would_move_at_50: "stable"}
    for session, cohort in expected.items():
        assert router.assign(session) == cohort
    for percent in (25, 50, 0, 100):
        router.set_percent(percent)
        for session, cohort in expected.items():
            assert router.assign(session) == cohort


def test_new_session_uses_current_percent_and_strict_bucket_boundary():
    router = StickyRouter()
    session = "boundary-ticket"
    router.set_percent(router.bucket(session))
    assert router.assign(session) == "stable"
    router.end_session(session)
    router.set_percent(router.bucket(session) + 1)
    assert router.assign(session) == "canary"


def test_abort_returns_sorted_drain_list_and_keeps_open_canary_sessions():
    router = StickyRouter()
    router.set_percent(100)
    for session in ("z-ticket", "a-ticket", "closed-ticket"):
        assert router.assign(session) == "canary"
    router.end_session("closed-ticket")
    assert router.abort() == ["a-ticket", "z-ticket"]
    assert router.aborted and router.canary_percent == 0
    for session in ("a-ticket", "z-ticket"):
        assert router.assign(session) == "canary"
    assert router.assign("new-ticket") == "stable"
    router.set_percent(100)
    assert router.assign("another-new-ticket") == "stable"
    assert router.abort() == ["a-ticket", "z-ticket"]
    router.end_session("a-ticket")
    assert router.abort() == ["z-ticket"]
    assert router.assign("a-ticket") == "stable"


def test_repeated_turn_does_not_recompute_bucket(monkeypatch):
    router = StickyRouter()
    router.set_percent(50)
    assert router.assign("ticket") in ("canary", "stable")
    original = router.assignments["ticket"]
    def unexpected_bucket(_):
        raise AssertionError("Existing session must use saved assignment")
    monkeypatch.setattr(router, "bucket", unexpected_bucket)
    assert router.assign("ticket") == original
