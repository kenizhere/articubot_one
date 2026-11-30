"""
SLAM stub for articubot_one.

Owned by the SLAM teammate. Safe to launch today: does nothing harmful.
When slam:=True is passed to nav.launch.py, this file is included and
Nav2 AMCL/map_server are disabled so only ONE source publishes map->odom.
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, LogInfo
from launch.substitutions import LaunchConfiguration
# from launch_ros.actions import Node  # TODO(SLAM owner): uncomment when enabling SLAM


def generate_launch_description():
    use_sim_time = LaunchConfiguration('use_sim_time')
    params_file = LaunchConfiguration('params_file')

    return LaunchDescription([
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='true',
            description='Use simulation clock'),
        DeclareLaunchArgument(
            'params_file',
            default_value='',
            description='Full path to SLAM params YAML (see config/slam_params.yaml)'),

        LogInfo(msg=[
            '[slam.launch.py] STUB active. use_sim_time=',
            use_sim_time,
            ' params_file=',
            params_file,
            ' — TODO(SLAM owner): start your SLAM node here.',
        ]),

        # TODO(SLAM owner): enable a real SLAM node, for example:
        #
        # Node(
        #     package='slam_toolbox',
        #     executable='async_slam_toolbox_node',
        #     name='slam_toolbox',
        #     output='screen',
        #     parameters=[
        #         params_file,
        #         {'use_sim_time': use_sim_time},
        #     ],
        # ),
    ])
