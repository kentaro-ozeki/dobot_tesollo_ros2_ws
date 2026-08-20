#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy, HistoryPolicy
from std_msgs.msg import String


class RobotDescriptionTopicNode(Node):
    def __init__(self) -> None:
        super().__init__('robot_description_topic_node')
        self.declare_parameter('robot_description', '')

        qos = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
            history=HistoryPolicy.KEEP_LAST,
            depth=1,
        )
        self.publisher = self.create_publisher(String, '/robot_description', qos)
        self.timer = self.create_timer(1.0, self.publish_description)

        self.publish_description()

    def publish_description(self) -> None:
        description = self.get_parameter('robot_description').get_parameter_value().string_value
        if not description:
            return
        msg = String()
        msg.data = description
        self.publisher.publish(msg)


def main(args=None) -> None:
    rclpy.init(args=args)
    node = RobotDescriptionTopicNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
