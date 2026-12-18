"""Start block perception, optionally starting the RealSense driver too."""

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    """Use explicit camera names so driver and detector topics agree."""
    share = get_package_share_directory('aero_vision')
    camera_namespace = LaunchConfiguration('camera_namespace')
    camera_name = LaunchConfiguration('camera_name')
    prefix = ['/', camera_namespace, '/', camera_name]
    return LaunchDescription([
        DeclareLaunchArgument('start_camera', default_value='true'),
        DeclareLaunchArgument('start_rviz', default_value='false'),
        DeclareLaunchArgument('camera_namespace', default_value='camera'),
        DeclareLaunchArgument('camera_name', default_value='camera'),
        DeclareLaunchArgument('camera_profile', default_value='640x480x15'),
        DeclareLaunchArgument('colour_profile',
                              default_value=LaunchConfiguration('camera_profile')),
        DeclareLaunchArgument('depth_profile',
                              default_value=LaunchConfiguration('camera_profile')),
        DeclareLaunchArgument('camera_config_file', default_value="''"),
        DeclareLaunchArgument('colour_reliability', default_value='best_effort'),
        DeclareLaunchArgument('depth_reliability', default_value='best_effort'),
        DeclareLaunchArgument('processing_rate_hz', default_value='10.0'),
        DeclareLaunchArgument('require_depth', default_value='false'),
        DeclareLaunchArgument('stabilize_colours', default_value='false'),
        DeclareLaunchArgument('use_sim_time', default_value='false'),
        DeclareLaunchArgument('params_file', default_value=share + '/config/blocks.yaml'),
        DeclareLaunchArgument('colour_ranges_file', default_value=''),
        DeclareLaunchArgument('rviz_config', default_value=share + '/rviz/blocks.rviz'),
        DeclareLaunchArgument('rviz_fixed_frame',
                              default_value=[camera_name, '_color_optical_frame']),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(PathJoinSubstitution([
                FindPackageShare('realsense2_camera'), 'launch', 'rs_launch.py'])),
            condition=IfCondition(LaunchConfiguration('start_camera')),
            launch_arguments={
                'camera_namespace': camera_namespace,
                'camera_name': camera_name,
                'enable_color': 'true',
                'enable_depth': 'true',
                'align_depth.enable': 'true',
                'enable_sync': 'true',
                'rgb_camera.color_profile': LaunchConfiguration('colour_profile'),
                'depth_module.depth_profile': LaunchConfiguration('depth_profile'),
                'config_file': LaunchConfiguration('camera_config_file'),
                'pointcloud.enable': 'false',
            }.items()),
        Node(
            package='aero_vision', executable='vision_node', name='vision_node',
            output='screen', parameters=[LaunchConfiguration('params_file'), {
                'image_topic': prefix + ['/color/image_raw'],
                'depth_topic': prefix + ['/aligned_depth_to_color/image_raw'],
                'camera_info_topic': prefix + ['/color/camera_info'],
                'colour_ranges_file': ParameterValue(
                    LaunchConfiguration('colour_ranges_file'), value_type=str),
                'colour_reliability': ParameterValue(
                    LaunchConfiguration('colour_reliability'), value_type=str),
                'depth_reliability': ParameterValue(
                    LaunchConfiguration('depth_reliability'), value_type=str),
                'processing_rate_hz': ParameterValue(
                    LaunchConfiguration('processing_rate_hz'), value_type=float),
                'require_depth': ParameterValue(
                    LaunchConfiguration('require_depth'), value_type=bool),
                'stabilize_colours': ParameterValue(
                    LaunchConfiguration('stabilize_colours'), value_type=bool),
                'use_sim_time': ParameterValue(
                    LaunchConfiguration('use_sim_time'), value_type=bool),
            }]),
        Node(
            package='rviz2', executable='rviz2', name='block_rviz', output='screen',
            condition=IfCondition(LaunchConfiguration('start_rviz')),
            arguments=['-d', LaunchConfiguration('rviz_config'),
                       '-f', LaunchConfiguration('rviz_fixed_frame')],
            parameters=[{'use_sim_time': ParameterValue(
                LaunchConfiguration('use_sim_time'), value_type=bool)}]),
    ])
