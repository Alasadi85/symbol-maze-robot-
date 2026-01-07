#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge
import cv2
import numpy as np
import os

from tensorflow.keras.models import load_model
from ament_index_python.packages import get_package_share_directory


class CNNNode(Node):
    def __init__(self):
        super().__init__('cnn_perception_node')

        # Sub / Pub
        self.image_sub = self.create_subscription(
            Image, '/camera/image_raw', self.image_callback, 10
        )
        self.symbol_pub = self.create_publisher(
            String, '/cnn_symbol', 10
        )

        self.bridge = CvBridge()

        # Load model (ROS2-safe path)
        pkg_path = get_package_share_directory('symbol_maze_robot')
        model_path = os.path.join(pkg_path, 'models', 'symbol_model.h5')

        if not os.path.exists(model_path):
            self.get_logger().error('CNN model not found')
            return

        self.model = load_model(model_path)
        self.classes = ['back', 'exit', 'left', 'right']

        self.get_logger().info('CNN Perception Node Started')

    def image_callback(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
        cv2.imshow("camera", frame)
        cv2.waitKey(1)
        img = cv2.resize(frame, (64, 64)) / 255.0
        img = np.expand_dims(img, axis=0)

        pred = self.model.predict(img, verbose=0)
        label = self.classes[np.argmax(pred)]
        conf = float(np.max(pred))

        out = String()
        out.data = f"{label}:{conf:.2f}"
        self.symbol_pub.publish(out)


def main():
    rclpy.init()
    node = CNNNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()

