#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan
from std_msgs.msg import String
import numpy as np


class MotionController(Node):
    def __init__(self):
        super().__init__('motion_controller')

        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.scan_sub = self.create_subscription(
            LaserScan, '/scan', self.lidar_callback, 10
        )
        self.symbol_sub = self.create_subscription(
            String, '/cnn_symbol', self.symbol_callback, 10
        )

        self.front = 10.0
        self.left = 10.0
        self.right = 10.0
        self.symbol = "none"

        self.timer = self.create_timer(0.1, self.control_loop)

        self.get_logger().info('Motion Controller Started')

    def symbol_callback(self, msg):
        self.symbol = msg.data.split(':')[0]

    def safe_min(self, array, default=10.0):
        """Return min of array or default if empty"""
        return np.min(array) if array.size > 0 else default

    def lidar_callback(self, msg):
        ranges = np.array(msg.ranges)
        ranges = np.nan_to_num(ranges, nan=msg.range_max, posinf=msg.range_max)

        n = len(ranges)
        center = n // 2

        # Use relative indexing (works on any LiDAR)
        front_slice = ranges[center - 5:center + 5]
        left_slice = ranges[int(0.65 * n):int(0.75 * n)]
        right_slice = ranges[int(0.25 * n):int(0.35 * n)]

        self.front = self.safe_min(front_slice)
        self.left = self.safe_min(left_slice)
        self.right = self.safe_min(right_slice)

    def control_loop(self):
        cmd = Twist()

        if self.symbol == "exit":
            self.cmd_pub.publish(cmd)
            return

        if self.front < 0.45:
            cmd.angular.z = 0.6 if self.left > self.right else -0.6
        else:
            cmd.linear.x = 0.15

        self.cmd_pub.publish(cmd)


def main():
    rclpy.init()
    node = MotionController()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()

