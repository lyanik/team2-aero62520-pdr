"""Check the VM launcher without requiring ROS, a camera or a display."""

import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[4]
LAUNCHER = ROOT / 'scripts/run_vision.sh'


@pytest.fixture
def workspace(tmp_path):
    """Provide a mock ROS workspace, shell setup and command endpoints."""
    root = tmp_path / 'vision workspace'
    scripts = root / 'scripts'
    scripts.mkdir(parents=True)
    shutil.copy2(LAUNCHER, scripts / LAUNCHER.name)
    install = root / 'install'
    install.mkdir()
    (install / 'setup.bash').write_text('# Mock workspace overlay\n')
    prefix = install / 'aero_vision'
    configs = prefix / 'share/aero_vision/config'
    configs.mkdir(parents=True)
    for name in ('blocks.yaml', 'camera_reliable.example.yaml', 'tabletop_trial.yaml'):
        shutil.copy2(ROOT / 'src/perception/aero_vision/config' / name, configs / name)
    setup = tmp_path / 'ros setup.bash'
    setup.write_text('# Mock ROS underlay\n')
    commands = tmp_path / 'bin'
    commands.mkdir()
    (commands / 'python3').write_text(
        '#!/usr/bin/env bash\nexec ' + shlex.quote(sys.executable) + ' "$@"\n')
    (commands / 'ros2').write_text('''#!/usr/bin/env bash
if [[ "$1 $2" == 'pkg prefix' ]]; then
  printf '%s\n' "$AERO_TEST_PREFIX"
elif [[ "$1 $2" == 'launch aero_vision' ]]; then
  printf '%s\n' "$@" > "$AERO_TEST_LAUNCH_LOG"
else
  exit 9
fi
''')
    (commands / 'colcon').write_text('''#!/usr/bin/env bash
printf '%s\n' "$@" > "$AERO_TEST_BUILD_LOG"
exit "${AERO_TEST_BUILD_EXIT:-0}"
''')
    for file in commands.iterdir():
        file.chmod(0o755)
    palette = tmp_path / 'colours with spaces.json'
    shutil.copy2(ROOT / 'src/perception/aero_vision/config/colours.example.json', palette)
    env = dict(os.environ, AERO_ROS_SETUP=str(setup), AERO_TEST_PREFIX=str(prefix),
               AERO_TEST_LAUNCH_LOG=str(tmp_path / 'launch.log'),
               AERO_TEST_BUILD_LOG=str(tmp_path / 'build.log'),
               PYTHONPATH=str(ROOT / 'src/perception/aero_vision'),
               PATH=str(commands) + os.pathsep + os.environ['PATH'])
    return root, palette, env


def run(workspace, *args, cwd=None):
    """Invoke the actual launcher with isolated fake ROS commands."""
    root, _, env = workspace
    return subprocess.run(['bash', str(root / 'scripts/run_vision.sh'), *args],
                          cwd=cwd or root, env=env, text=True, capture_output=True)


def test_build_and_launch_preserve_paths_with_spaces(workspace):
    """Build normally and deliver calibrated Reliable streams to the right install."""
    root, palette, env = workspace
    result = run(workspace, '--build', '--ranges', str(palette))
    assert result.returncode == 0, result.stderr
    assert Path(env['AERO_TEST_BUILD_LOG']).read_text().splitlines() == [
        'build', '--packages-up-to', 'aero_vision']
    args = Path(env['AERO_TEST_LAUNCH_LOG']).read_text().splitlines()
    assert 'colour_ranges_file:=' + str(palette) in args
    assert 'colour_reliability:=reliable' in args
    assert 'depth_reliability:=reliable' in args
    assert 'processing_rate_hz:=15.0' in args
    assert 'camera_profile:=640x480x15' in args
    assert 'stabilize_colours:=true' in args
    assert 'start_rviz:=true' in args
    assert any(str(root / 'install') in arg for arg in args)


def test_tabletop_is_explicit_and_rviz_can_be_disabled(workspace):
    """Keep experimental dark-pixel filtering out of the normal colour profile."""
    _, palette, env = workspace
    result = run(workspace, '--tabletop', '--no-rviz', '--ranges', str(palette))
    assert result.returncode == 0, result.stderr
    args = Path(env['AERO_TEST_LAUNCH_LOG']).read_text().splitlines()
    assert 'start_rviz:=false' in args
    assert any(arg.endswith('/config/tabletop_trial.yaml') for arg in args)


def test_raw_colour_diagnostics_can_disable_confirmation(workspace):
    """Allow observed frame labels to be compared with the confirmed output."""
    _, palette, env = workspace
    result = run(workspace, '--raw-colours', '--ranges', str(palette))
    assert result.returncode == 0, result.stderr
    args = Path(env['AERO_TEST_LAUNCH_LOG']).read_text().splitlines()
    assert 'stabilize_colours:=false' in args


@pytest.mark.parametrize('contents', [None, '{}', 'not json'])
def test_missing_or_invalid_requested_palette_never_starts_camera(workspace, contents):
    """Report the previous missing-file failure before starting camera/RViz."""
    _, palette, env = workspace
    if contents is None:
        palette.unlink()
    else:
        palette.write_text(contents)
    result = run(workspace, '--ranges', str(palette))
    assert result.returncode != 0
    assert not Path(env['AERO_TEST_LAUNCH_LOG']).exists()


def test_failed_build_does_not_run_an_old_install(workspace):
    """A failed rebuild must not silently start the previous Python executable."""
    _, palette, env = workspace
    env['AERO_TEST_BUILD_EXIT'] = '3'
    result = run(workspace, '--build', '--ranges', str(palette))
    assert result.returncode == 3
    assert not Path(env['AERO_TEST_LAUNCH_LOG']).exists()


def test_foreign_workspace_is_rejected(workspace):
    """Avoid starting a similarly named package from another sourced checkout."""
    _, palette, env = workspace
    env['AERO_TEST_PREFIX'] = '/some/other/workspace/install/aero_vision'
    result = run(workspace, '--ranges', str(palette))
    assert result.returncode != 0
    assert 'outside this workspace' in result.stderr
    assert not Path(env['AERO_TEST_LAUNCH_LOG']).exists()


def test_relative_palette_is_resolved_before_changing_directory(workspace):
    """Interpret a supplied relative path from the caller's directory."""
    root, palette, env = workspace
    result = run(workspace, '--ranges', palette.name, cwd=root.parent)
    assert result.returncode == 0, result.stderr
    assert 'colour_ranges_file:=' + str(palette) in Path(
        env['AERO_TEST_LAUNCH_LOG']).read_text().splitlines()


def test_help_does_not_require_ros():
    """Allow setup instructions to be read on development machines without ROS."""
    result = subprocess.run(['bash', str(LAUNCHER), '--help'], text=True, capture_output=True)
    assert result.returncode == 0
    assert '--build' in result.stdout
