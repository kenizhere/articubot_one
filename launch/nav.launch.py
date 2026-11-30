"""
Nav2 bringup for articubot_one.

Run the simulator in a separate terminal:
  ros2 launch articubot_one launch_sim.launch.py

Then:
  ros2 launch articubot_one nav.launch.py
"""

import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PythonExpression
from launch_ros.actions import Node


def generate_launch_description():
    pkg_share = get_package_share_directory('articubot_one')
    nav2_bringup_dir = get_package_share_directory('nav2_bringup')

    use_sim_time = LaunchConfiguration('use_sim_time')
    map_yaml = LaunchConfiguration('map')
    params_file = LaunchConfiguration('params_file')
    slam = LaunchConfiguration('slam')
    autostart = LaunchConfiguration('autostart')
    rviz_config = LaunchConfiguration('rviz_config')

    default_map = os.path.join(pkg_share, 'maps', 'placeholder.yaml')
    default_params = os.path.join(pkg_share, 'config', 'nav2_params.yaml')
    default_rviz = os.path.join(pkg_share, 'rviz', 'nav.rviz')
    default_slam_params = os.path.join(pkg_share, 'config', 'slam_params.yaml')

    declare_args = [
        DeclareLaunchArgument(
            'use_sim_time', default_value='true',
            description='Use /clock from Gazebo'),
        DeclareLaunchArgument(
            'map', default_value=default_map,
            description='Full path to map yaml (ignored when slam:=True)'),
        DeclareLaunchArgument(
            'params_file', default_value=default_params,
            description='Full path to Nav2 params YAML'),
        DeclareLaunchArgument(
            'slam', default_value='False',
            description='True: run launch/slam.launch.py and disable AMCL'),
        DeclareLaunchArgument(
            'autostart', default_value='true',
            description='Autostart Nav2 lifecycle nodes'),
        DeclareLaunchArgument(
            'rviz_config', default_value=default_rviz,
            description='RViz2 config file'),
    ]

    # Our stub (safe no-op until the SLAM owner fills it in).
    # When slam:=True, this will publish a map and odometry to the /map and /odom topics
    # When slam:=False, AMCL will be used to localize the robot.
    slam_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_share, 'launch', 'slam.launch.py')),
        condition=IfCondition(slam),
        launch_arguments={
            'use_sim_time': use_sim_time,
            'params_file': default_slam_params,
        }.items(),
    )

    # Never pass slam:=True into nav2_bringup — that would start their
    # slam_toolbox launch. We own SLAM via slam.launch.py instead.
    # When slam:=True, disable localization so AMCL does not also publish map->odom.
    nav2_bringup = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(nav2_bringup_dir, 'launch', 'bringup_launch.py')),
        launch_arguments={
            'slam': 'False',
            'use_localization': PythonExpression(['"', slam, '" == "False"']),
            'map': map_yaml,
            'use_sim_time': use_sim_time,
            'params_file': params_file,
            'autostart': autostart,
        }.items(),
    )

    rviz = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config],
        parameters=[{'use_sim_time': use_sim_time}],
        output='screen',
    )

    return LaunchDescription(declare_args + [
        slam_launch,
        nav2_bringup,
        rviz,
    ])
