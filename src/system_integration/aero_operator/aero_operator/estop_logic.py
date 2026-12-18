"""Decide whether the robot is e-stopped. Plain Python, so it can be unit tested without ROS.

The e-stop is engaged if ANY source asks for it:

* ``startup``   - the supervisor has just started and the operator panel has not spoken yet
                  (only if ``start_engaged`` is true, the default).
* ``operator``  - the operator panel's E-STOP button is pressed.
* ``button``    - the physical e-stop button on the robot is pressed (optional source).
* ``link_lost`` - no message from the operator panel for ``link_timeout_s`` seconds
                  (off when ``link_timeout_s`` is 0, the default).

Releasing the e-stop only lets the rover and arm accept commands again. The mission manager
stays PAUSED until the operator presses Start, so nothing moves by itself after a release.
"""


class EstopLogic:
    """Combine every e-stop source into one engaged / released decision."""

    def __init__(self, start_engaged: bool = True, link_timeout_s: float = 0.0) -> None:
        """Store the settings; times are seconds from any monotonic clock."""
        self.start_engaged = start_engaged
        self.link_timeout_s = link_timeout_s
        # None until the panel sends its first request
        self.operator_engaged: bool | None = None
        self.operator_last_seen: float | None = None
        self.button_pressed: bool = False

    def operator_request(self, engaged: bool, now: float) -> None:
        """Record a request from the operator panel (True = stop)."""
        self.operator_engaged = bool(engaged)
        self.operator_last_seen = now

    def button(self, pressed: bool) -> None:
        """Record the physical button state (True = pressed)."""
        self.button_pressed = bool(pressed)

    def reasons(self, now: float) -> list[str]:
        """Return the list of sources currently asking for an e-stop (empty = released)."""
        out: list[str] = []
        if self.operator_engaged is None:
            if self.start_engaged:
                out.append('startup')
        elif self.operator_engaged:
            out.append('operator')
        if self.button_pressed:
            out.append('button')
        if self.link_timeout_s > 0.0 and self.operator_last_seen is not None:
            if now - self.operator_last_seen > self.link_timeout_s:
                out.append('link_lost')
        return out

    def engaged(self, now: float) -> bool:
        """Return True if the robot must be stopped."""
        return bool(self.reasons(now))
