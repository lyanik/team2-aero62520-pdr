"""Check colour continuity and safe timestamp matching under depth starvation."""

from pathlib import Path
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from aero_vision.frame_buffer import FrameBuffer, stamp_ns  # noqa: E402


def image(milliseconds, frame='camera_color_optical_frame', width=640, height=480):
    """Create message metadata without needing a ROS installation."""
    seconds, nanos = divmod(round(milliseconds * 1_000_000), 1_000_000_000)
    return SimpleNamespace(width=width, height=height,
                           header=SimpleNamespace(frame_id=frame,
                                                  stamp=SimpleNamespace(sec=seconds,
                                                                        nanosec=nanos)))


def test_colour_flows_when_depth_is_absent():
    """No depth must not stall, repeat or suppress the current colour image."""
    buffer = FrameBuffer()
    for index in range(100):
        colour = image(index * 66)
        buffer.add_colour(colour)
        assert buffer.take() == (colour, None)
        assert buffer.take() is None


def test_burst_keeps_only_latest_colour():
    """A slow consumer must receive the latest frame rather than a backlog."""
    buffer = FrameBuffer()
    dropped = 0
    for index in range(100):
        dropped += int(buffer.add_colour(image(index * 66)))
    colour, depth = buffer.take()
    assert stamp_ns(colour) == 99 * 66 * 1_000_000
    assert depth is None and dropped == 99


def test_nearest_depth_is_chosen_and_not_reused():
    """Use the nearest capture time and never repeat one depth for another image."""
    buffer = FrameBuffer()
    far, near = image(970), image(1002)
    buffer.add_depth(far)
    buffer.add_depth(near)
    buffer.add_colour(image(1000))
    assert buffer.take()[1] is near
    buffer.add_colour(image(1066))
    assert buffer.take()[1] is None


@pytest.mark.parametrize('delta', [51, -51, 5000, -5000])
def test_out_of_tolerance_depth_is_not_attached(delta):
    """Depth arrival alone does not justify projecting unrelated colour pixels."""
    buffer = FrameBuffer(slop_sec=.05)
    buffer.add_depth(image(1000 + delta))
    buffer.add_colour(image(1000))
    assert buffer.take()[1] is None


@pytest.mark.parametrize('depth', [
    image(1000, frame='depth_optical_frame'),
    image(1000, width=320),
    image(1000, height=240),
])
def test_incompatible_depth_metadata_is_not_selected(depth):
    """Keep raw-depth geometry or another camera out of the colour pipeline."""
    buffer = FrameBuffer()
    buffer.add_depth(depth)
    buffer.add_colour(image(1000))
    assert buffer.take()[1] is None


def test_depth_history_is_bounded():
    """A depth-only stream cannot accumulate unbounded image messages."""
    buffer = FrameBuffer(queue_size=3)
    for index in range(100):
        buffer.add_depth(image(index * 66))
    assert len(buffer.depths) == 3
    assert buffer.take() is None


def test_sparse_depth_does_not_reduce_colour_output_rate():
    """Reproduce fast colour and 0.2 FPS depth without slowing colour detection."""
    buffer = FrameBuffer()
    outputs = matched = 0
    for index in range(100):
        colour = image(index * 100)
        buffer.add_colour(colour)
        if index % 50 == 0:
            buffer.add_depth(image(index * 100))
        selected, depth = buffer.take()
        assert selected is colour
        outputs += 1
        matched += depth is not None
    assert outputs == 100 and matched == 2
