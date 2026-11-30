#!/usr/bin/env python3
"""
Send a Nav2 goal (or waypoint route) using nav2_simple_commander.

Examples:
  ros2 run articubot_one go_to_goal.py
  ros2 run articubot_one go_to_goal.py --waypoints
"""

import argparse
import sys

from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
import rclpy


def make_pose(navigator: BasicNavigator, x: float, y: float, z: float = 0.0) -> PoseStamped:
    pose = PoseStamped()
    pose.header.frame_id = 'map'
    pose.header.stamp = navigator.get_clock().now().to_msg()
    pose.pose.position.x = x
    pose.pose.position.y = y
    pose.pose.position.z = z
    pose.pose.orientation.w = 1.0
    return pose


def run_single_goal(navigator: BasicNavigator) -> int:
    # Set initial pose in map (adjust to where the robot actually starts).
    initial = make_pose(navigator, 0.0, 0.0)
    navigator.setInitialPose(initial)

    navigator.waitUntilNav2Active()

    goal = make_pose(navigator, 1.5, 0.5)
    navigator.goToPose(goal)

    while not navigator.isTaskComplete():
        feedback = navigator.getFeedback()
        if feedback:
            print(
                f'Distance remaining: '
                f'{feedback.distance_remaining:.2f} m'
            )

    result = navigator.getResult()
    if result == TaskResult.SUCCEEDED:
        print('Goal succeeded')
        return 0
    if result == TaskResult.CANCELED:
        print('Goal was canceled')
        return 1
    if result == TaskResult.FAILED:
        print('Goal failed')
        return 2
    print(f'Goal finished with status: {result}')
    return 3


def run_waypoints(navigator: BasicNavigator) -> int:
    initial = make_pose(navigator, 0.0, 0.0)
    navigator.setInitialPose(initial)
    navigator.waitUntilNav2Active()

    waypoints = [
        make_pose(navigator, 1.0, 0.0),
        make_pose(navigator, 1.0, 1.0),
        make_pose(navigator, 0.0, 1.0),
        make_pose(navigator, 0.0, 0.0),
    ]

    navigator.followWaypoints(waypoints)

    while not navigator.isTaskComplete():
        feedback = navigator.getFeedback()
        if feedback:
            print(
                f'Executing waypoint {feedback.current_waypoint + 1}/'
                f'{len(waypoints)}'
            )

    result = navigator.getResult()
    if result == TaskResult.SUCCEEDED:
        print('Waypoints succeeded')
        return 0
    if result == TaskResult.CANCELED:
        print('Waypoints canceled')
        return 1
    if result == TaskResult.FAILED:
        print('Waypoints failed')
        return 2
    print(f'Waypoints finished with status: {result}')
    return 3


def main() -> int:
    parser = argparse.ArgumentParser(description='Nav2 goal / waypoint helper')
    parser.add_argument(
        '--waypoints',
        action='store_true',
        help='Follow a short waypoint route instead of a single goal',
    )
    args = parser.parse_args()

    rclpy.init()
    navigator = BasicNavigator()

    try:
        if args.waypoints:
            code = run_waypoints(navigator)
        else:
            code = run_single_goal(navigator)
    finally:
        try:
            navigator.lifecycleShutdown()
        except Exception:
            pass
        try:
            rclpy.shutdown()
        except Exception:
            pass

    return code


if __name__ == '__main__':
    sys.exit(main())
