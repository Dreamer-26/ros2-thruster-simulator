"""ROS 2 bridge between Twist commands and simulated RPM."""
import time

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from rcl_interfaces.msg import ParameterDescriptor
from std_msgs.msg import Float64

from motor_sim.model import MotorPair


class Controller(Node):
    def __init__(self):
        super().__init__('motor_controller')

        def setting(name, default):
            return self.declare_parameter(
                name, default, ParameterDescriptor(read_only=True)).value

        self.motors = MotorPair(setting('max_rpm', 1000.0),
                                setting('ramp_rate', 1000.0),
                                setting('timeout', 1.0))
        self.left = self.create_publisher(Float64, 'left_rpm', 10)
        self.right = self.create_publisher(Float64, 'right_rpm', 10)
        self.sub = self.create_subscription(Twist, 'cmd_vel', self.receive, 1)
        self.previous = time.monotonic()
        self.timer = self.create_timer(0.05, self.update)
        self.get_logger().info('Ready for cmd_vel. Publishing both RPM readings at 20 Hz.')

    def receive(self, msg):
        self.motors.command(msg.linear.x, msg.angular.z, time.monotonic())

    def update(self):
        now = time.monotonic()
        left, right = self.motors.step(now, now - self.previous)
        self.previous = now
        self.left.publish(Float64(data=left))
        self.right.publish(Float64(data=right))


def main(args=None):
    rclpy.init(args=args)
    node = Controller()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
