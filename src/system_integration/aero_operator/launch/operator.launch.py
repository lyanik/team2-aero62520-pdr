"""Laptop: start the operator panel."""

from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description() -> LaunchDescription:
    """Start operator_panel."""
    return LaunchDescription([
        Node(package='aero_operator', executable='operator_panel',
             name='operator_panel', output='screen'),
    ])
