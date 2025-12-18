"""
Unitree Robot Interface for the AI Robotics Course Platform

This module provides a standardized interface for interacting with Unitree robots
in the educational context. It abstracts the low-level ROS 2 communication and
provides high-level methods for controlling the robot in educational scenarios.
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from sensor_msgs.msg import JointState, Imu
from geometry_msgs.msg import Twist
from builtin_interfaces.msg import Time
from rosgraph_msgs.msg import Clock

import numpy as np
import time
import json
from typing import Dict, List, Optional, Tuple, Any


class UnitreeRobotInterface(Node):
    """
    Interface class for Unitree robots (e.g., Go1, A1) for educational purposes.
    Provides simplified methods for common robotics operations in the course.
    """

    def __init__(self, robot_model: str = "go1", namespace: str = ""):
        """
        Initialize the Unitree robot interface.

        Args:
            robot_model: The specific Unitree robot model (go1, a1, etc.)
            namespace: Optional namespace for the robot
        """
        super().__init__(f'unitree_{robot_model}_interface')

        self.robot_model = robot_model
        self.namespace = namespace
        self.namespace_prefix = f"/{namespace}/" if namespace else "/"

        # Initialize publishers
        self.cmd_vel_publisher = self.create_publisher(
            Twist,
            f'{self.namespace_prefix}cmd_vel',
            10
        )

        self.joint_cmd_publisher = self.create_publisher(
            JointState,
            f'{self.namespace_prefix}joint_group_position_controller/commands',
            10
        )

        # Initialize subscribers
        self.joint_state_subscriber = self.create_subscription(
            JointState,
            f'{self.namespace_prefix}joint_states',
            self.joint_state_callback,
            10
        )

        self.imu_subscriber = self.create_subscription(
            Imu,
            f'{self.namespace_prefix}imu',
            self.imu_callback,
            10
        )

        # Robot state storage
        self.current_joint_states = JointState()
        self.current_imu_data = Imu()
        self.is_connected = False

        # Timer for connection check
        self.connection_timer = self.create_timer(1.0, self.check_connection)

        self.get_logger().info(f'Unitree {robot_model} interface initialized')

    def joint_state_callback(self, msg: JointState):
        """Callback for joint state updates."""
        self.current_joint_states = msg
        if not self.is_connected:
            self.is_connected = True
            self.get_logger().info('Robot connected and ready')

    def imu_callback(self, msg: Imu):
        """Callback for IMU data."""
        self.current_imu_data = msg

    def check_connection(self):
        """Check if robot is connected and responding."""
        if self.current_joint_states.name:
            self.is_connected = True
        else:
            self.is_connected = False

    def move_to_position(self, joint_positions: Dict[str, float], duration: float = 2.0):
        """
        Move joints to specified positions.

        Args:
            joint_positions: Dictionary mapping joint names to target positions (radians)
            duration: Time to complete the movement (seconds)
        """
        if not self.is_connected:
            self.get_logger().error('Robot not connected')
            return False

        joint_msg = JointState()
        joint_msg.header.stamp = self.get_clock().now().to_msg()
        joint_msg.name = list(joint_positions.keys())
        joint_msg.position = list(joint_positions.values())

        self.joint_cmd_publisher.publish(joint_msg)
        time.sleep(duration)

        return True

    def move_base(self, linear_x: float = 0.0, linear_y: float = 0.0, angular_z: float = 0.0):
        """
        Move the robot base using differential drive commands.

        Args:
            linear_x: Linear velocity in x direction (forward/backward)
            linear_y: Linear velocity in y direction (strafe)
            angular_z: Angular velocity around z axis (turning)
        """
        if not self.is_connected:
            self.get_logger().error('Robot not connected')
            return False

        twist_msg = Twist()
        twist_msg.linear.x = linear_x
        twist_msg.linear.y = linear_y
        twist_msg.angular.z = angular_z

        self.cmd_vel_publisher.publish(twist_msg)
        return True

    def stop_motion(self):
        """Stop all robot motion."""
        self.move_base(0.0, 0.0, 0.0)
        self.move_to_position({})  # Stop joint movements

    def get_joint_positions(self) -> Dict[str, float]:
        """Get current joint positions."""
        return dict(zip(self.current_joint_states.name, self.current_joint_states.position))

    def get_imu_data(self) -> Dict[str, Any]:
        """Get current IMU data."""
        return {
            'orientation': {
                'x': self.current_imu_data.orientation.x,
                'y': self.current_imu_data.orientation.y,
                'z': self.current_imu_data.orientation.z,
                'w': self.current_imu_data.orientation.w
            },
            'angular_velocity': {
                'x': self.current_imu_data.angular_velocity.x,
                'y': self.current_imu_data.angular_velocity.y,
                'z': self.current_imu_data.angular_velocity.z
            },
            'linear_acceleration': {
                'x': self.current_imu_data.linear_acceleration.x,
                'y': self.current_imu_data.linear_acceleration.y,
                'z': self.current_imu_data.linear_acceleration.z
            }
        }

    def execute_preset_motion(self, motion_name: str) -> bool:
        """
        Execute a preset motion pattern for educational demonstrations.

        Args:
            motion_name: Name of the preset motion (e.g., 'wave', 'sit', 'stand', 'dance')

        Returns:
            True if motion was executed successfully, False otherwise
        """
        if not self.is_connected:
            self.get_logger().error('Robot not connected')
            return False

        # Define preset motions for educational purposes
        preset_motions = {
            'wave': {
                # Example motion for Go1 robot - waving front leg
                'FR_0': 0.0, 'FR_1': -1.0, 'FR_2': 1.5,  # Front right leg
                'FL_0': 0.0, 'FL_1': -1.0, 'FL_2': 1.5,  # Front left leg
                'RR_0': 0.0, 'RR_1': -0.9, 'RR_2': 1.5,  # Rear right leg
                'RL_0': 0.0, 'RL_1': -0.9, 'RL_2': 1.5,  # Rear left leg
            },
            'sit': {
                # Sitting position
                'FR_0': 0.0, 'FR_1': -0.7, 'FR_2': 0.0,
                'FL_0': 0.0, 'FL_1': -0.7, 'FL_2': 0.0,
                'RR_0': 0.0, 'RR_1': -1.2, 'RR_2': -1.5,
                'RL_0': 0.0, 'RL_1': -1.2, 'RL_2': -1.5,
            },
            'stand': {
                # Standing position
                'FR_0': 0.0, 'FR_1': -0.9, 'FR_2': 1.8,
                'FL_0': 0.0, 'FL_1': -0.9, 'FL_2': 1.8,
                'RR_0': 0.0, 'RR_1': -0.9, 'RR_2': 1.8,
                'RL_0': 0.0, 'RL_1': -0.9, 'RL_2': 1.8,
            }
        }

        if motion_name not in preset_motions:
            self.get_logger().error(f'Unknown motion: {motion_name}')
            return False

        return self.move_to_position(preset_motions[motion_name], duration=2.0)

    def get_robot_telemetry(self) -> Dict[str, Any]:
        """
        Get comprehensive robot telemetry for monitoring and logging.

        Returns:
            Dictionary containing various robot state information
        """
        return {
            'timestamp': self.get_clock().now().nanoseconds,
            'connection_status': self.is_connected,
            'joint_states': self.get_joint_positions(),
            'imu_data': self.get_imu_data(),
            'robot_model': self.robot_model,
            'namespace': self.namespace
        }

    def execute_trajectory(self, trajectory: List[Dict[str, float]],
                          time_between_points: float = 0.1) -> bool:
        """
        Execute a trajectory defined as a series of joint positions.

        Args:
            trajectory: List of dictionaries with joint positions
            time_between_points: Time interval between trajectory points

        Returns:
            True if trajectory was executed successfully, False otherwise
        """
        if not self.is_connected:
            self.get_logger().error('Robot not connected')
            return False

        for point in trajectory:
            if not self.move_to_position(point, duration=time_between_points):
                return False
            time.sleep(time_between_points)

        return True


def main(args=None):
    """Main function for testing the Unitree interface."""
    rclpy.init(args=args)

    # Create interface for Go1 robot
    robot_interface = UnitreeRobotInterface(robot_model="go1")

    # Test basic functionality
    print("Testing Unitree robot interface...")

    # Wait for connection
    timeout = 10  # seconds
    start_time = time.time()
    while not robot_interface.is_connected and (time.time() - start_time) < timeout:
        time.sleep(0.1)

    if robot_interface.is_connected:
        print("Robot connected successfully!")

        # Test preset motion
        robot_interface.execute_preset_motion('sit')
        time.sleep(2)
        robot_interface.execute_preset_motion('stand')
        time.sleep(2)

        # Test joint positions
        joints = robot_interface.get_joint_positions()
        print(f"Current joint positions: {joints}")

        # Test IMU data
        imu = robot_interface.get_imu_data()
        print(f"Current IMU data: {imu}")

        # Test stopping
        robot_interface.stop_motion()
    else:
        print("Failed to connect to robot")

    rclpy.spin_once(robot_interface, timeout_sec=0.1)
    robot_interface.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()