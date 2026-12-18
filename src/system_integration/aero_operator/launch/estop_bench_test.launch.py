"""Bench test on one laptop: supervisor + panel + a twist_mux whose output goes nowhere."""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description() -> LaunchDescription:
    """Start everything needed to test the e-stop without the robot."""
    share = Path(get_package_share_directory('aero_operator'))
    return LaunchDescription([
        Node(package='aero_operator', executable='safety_supervisor',
             name='safety_supervisor', output='screen',
             parameters=[str(share / 'config' / 'safety_supervisor.yaml')]),
        Node(package='aero_operator', executable='operator_panel',
             name='operator_panel', output='screen'),
        Node(package='twist_mux', executable='twist_mux', name='twist_mux',
             output='screen',
             parameters=[str(share / 'config' / 'twist_mux_test.yaml')],
             # NOT /cmd_vel: the test output goes to a topic nothing listens to.
             remappings=[('cmd_vel_out', '/aero/cmd_vel/mux_test_out')]),
    ])
