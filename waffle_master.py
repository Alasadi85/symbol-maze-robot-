import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, LaserScan
from geometry_msgs.msg import Twist
from cv_bridge import CvBridge
import cv2
import numpy as np
import time

class WaffleMazeMaster(Node):
    def __init__(self):
        super().__init__('waffle_maze_master')
        self.bridge = CvBridge()
        self.publisher_ = self.create_publisher(Twist, '/cmd_vel', 10)
        
        # Subscriptions
        self.cam_sub = self.create_subscription(Image, '/camera/image_raw', self.image_callback, 10)
        self.scan_sub = self.create_subscription(LaserScan, '/scan', self.scan_callback, 10)
        
        self.dist_to_wall = 10.0
        self.is_turning = False
        self.get_logger().info("Robot Started: Looking for Symbols and Walls...")

    def scan_callback(self, msg):
        # Check the distance directly in front (index 0)
        self.dist_to_wall = msg.ranges[0]

    def image_callback(self, msg):
        if self.is_turning:
            return

        # Convert and Crop image to focus on the center (where symbols are)
        frame = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        h, w, _ = frame.shape
        # Focus on a center box
        roi = frame[int(h/3):int(2*h/3), int(w/3):int(2*w/3)]
        
        action = self.get_symbol_action(roi)
        move = Twist()

        # LOGIC: If too close to wall OR symbol detected
        if self.dist_to_wall < 0.8: 
            if action == "LEFT":
                self.execute_turn(1.57) # 90 deg Left
            elif action == "RIGHT":
                self.execute_turn(-1.57) # 90 deg Right
            elif action == "EXIT":
                self.get_logger().info("EXIT FOUND")
                self.publisher_.publish(Twist()) # Stop
                rclpy.shutdown()
            else:
                # Wall hit but no symbol? Randomly turn to avoid getting stuck
                self.get_logger().info("Wall detected! No symbol seen, avoiding...")
                self.execute_turn(1.57)
        else:
            # Clear path -> Move forward
            move.linear.x = 0.2
            self.publisher_.publish(move)

    def get_symbol_action(self, img):
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        
        # Green Range (LEFT)
        green_mask = cv2.inRange(hsv, (40, 50, 50), (80, 255, 255))
        # Red Range (RIGHT) - Covers both ends of the HSV spectrum
        red_mask1 = cv2.inRange(hsv, (0, 70, 50), (10, 255, 255))
        red_mask2 = cv2.inRange(hsv, (170, 70, 50), (180, 255, 255))
        red_mask = red_mask1 | red_mask2
        # Blue Range (EXIT)
        blue_mask = cv2.inRange(hsv, (100, 150, 0), (140, 255, 255))

        if np.sum(green_mask) > 5000: return "LEFT"
        if np.sum(red_mask) > 5000: return "RIGHT"
        if np.sum(blue_mask) > 5000: return "EXIT"
        return "NONE"

    def execute_turn(self, angle):
        self.is_turning = True
        move = Twist()
        # Stop forward motion
        self.publisher_.publish(Twist())
        time.sleep(0.5)
        
        # Start Rotation
        move.angular.z = 0.5 if angle > 0 else -0.5
        self.publisher_.publish(move)
        
        # Wait for turn (roughly 3 seconds for 90 degrees at 0.5 rad/s)
        time.sleep(3.1) 
        
        self.publisher_.publish(Twist()) # Stop
        self.is_turning = False

def main():
    rclpy.init()
    node = WaffleMazeMaster()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
