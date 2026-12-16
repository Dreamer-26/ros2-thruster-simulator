"""Run manually with one simulator at default settings and no other command source."""
import time
import rclpy
from geometry_msgs.msg import Twist
from std_msgs.msg import Float64


def main():
    rclpy.init()
    node = rclpy.create_node('motor_sim_check')
    pub = node.create_publisher(Twist, 'cmd_vel', 10)
    readings = [None, None]
    for i, topic in enumerate(['left_rpm', 'right_rpm']):
        def record(msg, index=i):
            readings[index] = msg.data
        node.create_subscription(Float64, topic, record, 10)
    try:
        deadline = time.monotonic() + 8
        while pub.get_subscription_count() == 0 or None in readings:
            if time.monotonic() > deadline:
                raise SystemExit('Missing controller or RPM topics. Check ROS_DOMAIN_ID.')
            rclpy.spin_once(node, timeout_sec=0.1)
        for name, v, w, expected in [
                ('forward', 0.5, 0.0, [500, 500]),
                ('left turn', 0.5, 0.4, [300, 700]),
                ('reverse', -0.5, 0.0, [-500, -500]),
                ('limit', 1.5, 0.0, [1000, 1000]),
                ('timeout', None, None, [0, 0])]:
            readings[:] = [None, None]
            start = time.monotonic()
            next_send = start
            while time.monotonic() - start < 2.7:
                if v is not None and time.monotonic() >= next_send:
                    msg = Twist()
                    msg.linear.x, msg.angular.z = v, w
                    pub.publish(msg)
                    next_send = time.monotonic() + 0.1
                rclpy.spin_once(node, timeout_sec=0.02)
            print(name, 'observed', readings, 'expected', expected)
            if readings != expected:
                raise SystemExit('FAIL. Check parameters and other command publishers.')
        print('PASS. Five live checks completed.')
    finally:
        pub.publish(Twist())
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
