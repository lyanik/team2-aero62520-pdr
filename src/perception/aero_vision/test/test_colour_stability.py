"""Check colour voting without carrying stale geometry or depth across frames."""

import copy
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from aero_vision.colour_stability import ColourStability  # noqa: E402


def item(colour='pink', x=100, position=None):
    """Create a fresh observation with independently valid or invalid depth."""
    return {'colour': colour, 'shape': 'rectangle', 'bbox': [x, 100, 100, 80],
            'centre_px': [x + 50., 140.], 'position_m': position,
            'depth_status': 'ok' if position is not None else 'depth_unavailable'}


def test_initial_confirmation_and_single_frame_colour_outlier():
    """Four recent agreeing observations confirm a label and suppress one outlier."""
    history = ColourStability()
    for index in range(5):
        observed = item(position=[index / 100., 0., .7])
        before = copy.deepcopy(observed)
        result, = history.update([observed], index / 15.)
        assert result['colour'] == ('unknown' if index < 3 else 'pink')
        assert result['position_m'] == observed['position_m']
        assert observed == before
    raw = item('red', position=[.5, .1, .8])
    result, = history.update([raw], 5 / 15.)
    assert result['colour'] == 'pink'
    assert result['colour_raw'] == 'red'
    assert result['colour_status'] == 'confirmed'
    assert result['bbox'] == raw['bbox']
    assert result['position_m'] == [.5, .1, .8]


def test_alternating_warm_labels_remain_unknown_until_agreement():
    """An unstable three-way classification must not become a stable wrong guess."""
    history = ColourStability()
    sequence = ['red', 'orange', 'pink'] * 4 + ['orange'] * 5
    for index, colour in enumerate(sequence):
        result, = history.update([item(colour)], index / 15.)
        if index < 12:
            assert result['colour'] == 'unknown'
    assert result['colour'] == 'orange'


def test_unstable_votes_do_not_keep_a_confirmed_label_indefinitely():
    """Drop confidence once agreement is lost instead of freezing the old colour."""
    history = ColourStability()
    for index in range(5):
        history.update([item()], index / 15.)
    for index, colour in enumerate(['red', 'orange', 'red', 'orange', 'red'], start=5):
        result, = history.update([item(colour)], index / 15.)
    assert result['colour'] == 'unknown'
    assert result['colour_status'] == 'pending'


def test_detection_list_order_is_not_used_as_object_identity():
    """Two separate blocks keep their own votes when output sorting changes."""
    history = ColourStability()
    for index in range(5):
        inputs = [item('pink', 100), item('orange', 300)]
        if index % 2:
            inputs.reverse()
        results = history.update(inputs, index / 15.)
    assert {result['bbox'][0]: result['colour'] for result in results} == {
        100: 'pink', 300: 'orange'}


def test_missing_depth_and_missing_objects_are_never_replayed():
    """Colour votes must not retain a past valid point or invent an absent block."""
    history = ColourStability()
    for index in range(5):
        history.update([item(position=[0., 0., .7])], index / 15.)
    result, = history.update([item()], 5 / 15.)
    assert result['colour'] == 'pink'
    assert result['position_m'] is None
    assert result['depth_status'] == 'depth_unavailable'
    assert history.update([], 6 / 15.) == []
    result, = history.update([item()], 1.)
    assert result['colour'] == 'unknown'
    assert result['position_m'] is None


@pytest.mark.parametrize('change', ['jump', 'clock', 'frame'])
def test_new_geometry_or_clock_resets_colour_confirmation(change):
    """Do not transfer a colour across a teleport, frame change or clock rewind."""
    history = ColourStability()
    for index in range(5):
        history.update([item()], index / 15., frame_key=('camera', 640, 480))
    result, = history.update(
        [item(x=400 if change == 'jump' else 100)],
        0. if change == 'clock' else 5 / 15.,
        frame_key=('camera', 1280, 720) if change == 'frame' else ('camera', 640, 480))
    assert result['colour'] == 'unknown'


def test_merge_ambiguity_discards_old_histories_and_can_recover():
    """A merged region must start fresh and must not poison matching forever."""
    history = ColourStability()
    for index in range(5):
        history.update([item('red', 100), item('orange', 180)], index / 15.)
    merged = item('pink', 140)
    merged['bbox'] = [100, 100, 180, 80]
    for index in range(5, 10):
        result, = history.update([merged], index / 15.)
        if index == 5:
            assert result['colour'] == 'unknown'
    assert result['colour'] == 'pink'
    assert len(history.tracks) == 1


def test_votes_expire_even_when_observations_continue():
    """Ancient votes cannot accumulate into confidence at arbitrarily low FPS."""
    history = ColourStability(vote_window=.1)
    for index in range(10):
        result, = history.update([item()], index * .2)
        assert result['colour'] == 'unknown'


def test_invalid_confirmation_settings_are_rejected():
    """Reject impossible voting requirements before processing any camera image."""
    with pytest.raises(ValueError):
        ColourStability(confirmations=6, history_size=5)
