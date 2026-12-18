"""NUC: start the safety supervisor."""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description() -> LaunchDescription:
    """Start safety_supervisor with config/safety_supervisor.yaml."""
    config = str(Path(get_package_share_directory('aero_operator'))
                 / 'config' / 'safety_supervisor.yaml')
    return LaunchDescription([
        Node(package='aero_operator', executable='safety_supervisor',
             name='safety_supervisor', output='screen', parameters=[config]),
    ])
