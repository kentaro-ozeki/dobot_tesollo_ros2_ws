#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState


class Dg4fJointStateRelay(Node):
    def __init__(self) -> None:
        super().__init__('dg4f_joint_state_relay')
        self.declare_parameter('input_topic', '/dg4f/joint_states')
        self.declare_parameter('output_topic', '/joint_states')

        input_topic = str(self.get_parameter('input_topic').value)
        output_topic = str(self.get_parameter('output_topic').value)

        self.pub = self.create_publisher(JointState, output_topic, 50)
        self.sub = self.create_subscription(
            JointState,
            input_topic,
            self._cb,
            50,
        )

        self.get_logger().info(f'Relaying joint states: {input_topic} -> {output_topic}')

    def _cb(self, msg: JointState) -> None:
        self.pub.publish(msg)


def main(args=None) -> None:
    rclpy.init(args=args)
    node = Dg4fJointStateRelay()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
