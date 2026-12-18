"""Unit tests for the e-stop decision (no ROS needed)."""

from aero_operator.estop_logic import EstopLogic


def test_starts_engaged_until_operator_speaks():
    logic = EstopLogic()
    assert logic.reasons(0.0) == ['startup']
    logic.operator_request(False, 1.0)
    assert not logic.engaged(1.0)


def test_can_start_released_for_bench_work():
    assert not EstopLogic(start_engaged=False).engaged(0.0)


def test_operator_press_and_release():
    logic = EstopLogic()
    logic.operator_request(True, 0.0)
    assert logic.reasons(0.0) == ['operator']
    logic.operator_request(False, 1.0)
    assert not logic.engaged(1.0)


def test_button_overrides_operator_release():
    logic = EstopLogic()
    logic.operator_request(False, 0.0)
    logic.button(True)
    assert logic.reasons(0.0) == ['button']
    logic.button(False)
    assert not logic.engaged(0.0)


def test_both_sources_listed():
    logic = EstopLogic()
    logic.operator_request(True, 0.0)
    logic.button(True)
    assert logic.reasons(0.0) == ['operator', 'button']


def test_link_timeout_off_by_default():
    logic = EstopLogic()
    logic.operator_request(False, 0.0)
    assert not logic.engaged(1000.0)


def test_link_lost_engages_and_recovers():
    logic = EstopLogic(link_timeout_s=2.0)
    logic.operator_request(False, 0.0)
    assert not logic.engaged(1.9)
    assert logic.reasons(2.1) == ['link_lost']
    logic.operator_request(False, 2.5)
    assert not logic.engaged(2.5)
