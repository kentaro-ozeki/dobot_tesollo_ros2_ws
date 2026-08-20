#!/usr/bin/env python3

import time
from typing import List

import rclpy
from builtin_interfaces.msg import Duration
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

from dobot_msgs_v3.srv import EnableRobot, MovJ, SpeedFactor, Sync


class Cr5Dg3fMContinuousCell(Node):
    def __init__(self) -> None:
        super().__init__('cr5_dg3f_m_continuous_cell')

        self.declare_parameter('use_dobot_mock', False)
        self.declare_parameter('dobot_mock_move_sec', 1.0)
        self.declare_parameter('speed_ratio', 20)
        self.declare_parameter('loop_wait_sec', 0.3)
        self.declare_parameter('gripper_traj_sec', 1.0)
        self.declare_parameter('dg3f_m_controller_name', 'dg3f_m_controller')
        self.declare_parameter('pose_a', [50.0, -8.0, 0.0, 0.0, 0.0, 0.0])
        self.declare_parameter('pose_b', [0.0, -8.0, 0.0, 0.0, 0.0, 0.0])
        self.declare_parameter('gripper_open_positions', [0.0] * 12)
        self.declare_parameter('gripper_close_positions', [0.8] * 12)

        self.use_dobot_mock = bool(self.get_parameter('use_dobot_mock').value)
        self.dobot_mock_move_sec = float(self.get_parameter('dobot_mock_move_sec').value)
        self.speed_ratio = int(self.get_parameter('speed_ratio').value)
        self.loop_wait_sec = float(self.get_parameter('loop_wait_sec').value)
        self.gripper_traj_sec = float(self.get_parameter('gripper_traj_sec').value)
        self.dg3f_m_controller_name = str(self.get_parameter('dg3f_m_controller_name').value)
        self.pose_a = self._read_pose_param('pose_a')
        self.pose_b = self._read_pose_param('pose_b')
        self.gripper_open_positions = self._read_gripper_positions_param('gripper_open_positions')
        self.gripper_close_positions = self._read_gripper_positions_param('gripper_close_positions')

        self.dg3f_m_joint_names = [
            'j_dg_1_1', 'j_dg_1_2', 'j_dg_1_3', 'j_dg_1_4',
            'j_dg_2_1', 'j_dg_2_2', 'j_dg_2_3', 'j_dg_2_4',
            'j_dg_3_1', 'j_dg_3_2', 'j_dg_3_3', 'j_dg_3_4',
        ]

        self.enable_robot_client = None
        self.speed_factor_client = None
        self.movj_client = None
        self.sync_client = None
        if not self.use_dobot_mock:
            self.enable_robot_client = self.create_client(EnableRobot, '/dobot_bringup_v3/srv/EnableRobot')
            self.speed_factor_client = self.create_client(SpeedFactor, '/dobot_bringup_v3/srv/SpeedFactor')
            self.movj_client = self.create_client(MovJ, '/dobot_bringup_v3/srv/MovJ')
            self.sync_client = self.create_client(Sync, '/dobot_bringup_v3/srv/Sync')
        else:
            self.get_logger().warn(
                'CR5 mock mode enabled. No real dobot services are used '
                f'(dobot_mock_move_sec={self.dobot_mock_move_sec}).'
            )

        self.dg3f_m_traj_pubs = []
        primary_topic = f'/dg3f_m/{self.dg3f_m_controller_name}/joint_trajectory'
        self.dg3f_m_traj_pubs.append(self.create_publisher(JointTrajectory, primary_topic, 10))

        fallback_topic = '/dg3f_m/dg3f_m_controller/joint_trajectory'
        if fallback_topic != primary_topic:
            self.dg3f_m_traj_pubs.append(self.create_publisher(JointTrajectory, fallback_topic, 10))

        topics = [pub.topic_name for pub in self.dg3f_m_traj_pubs]
        self.get_logger().info(f'DG3F-M trajectory topics: {topics}')

    def _read_pose_param(self, name: str) -> List[float]:
        raw = list(self.get_parameter(name).value)
        if len(raw) != 6:
            raise ValueError(f'{name} must contain 6 values [x, y, z, rx, ry, rz]')
        return [float(v) for v in raw]

    def _read_gripper_positions_param(self, name: str) -> List[float]:
        raw = list(self.get_parameter(name).value)
        if len(raw) != len(self.dg3f_m_joint_names):
            raise ValueError(f'{name} must contain {len(self.dg3f_m_joint_names)} values')
        return [float(v) for v in raw]

    def _wait_service(self, client, name: str) -> None:
        while rclpy.ok() and not client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info(f'waiting for service: {name}')

    def _call_service(self, client, request, service_name: str):
        future = client.call_async(request)
        rclpy.spin_until_future_complete(self, future, timeout_sec=10.0)
        if not future.done():
            raise RuntimeError(f'timeout while calling {service_name}')
        if future.exception() is not None:
            raise RuntimeError(f'{service_name} failed: {future.exception()}')
        response = future.result()
        if response is None:
            raise RuntimeError(f'{service_name} returned empty response')
        return response

    def wait_interfaces(self) -> None:
        if not self.use_dobot_mock:
            self._wait_service(self.enable_robot_client, '/dobot_bringup_v3/srv/EnableRobot')
            self._wait_service(self.speed_factor_client, '/dobot_bringup_v3/srv/SpeedFactor')
            self._wait_service(self.movj_client, '/dobot_bringup_v3/srv/MovJ')
            self._wait_service(self.sync_client, '/dobot_bringup_v3/srv/Sync')

        while rclpy.ok() and sum(pub.get_subscription_count() for pub in self.dg3f_m_traj_pubs) == 0:
            topic_states = ', '.join(
                f'{pub.topic_name}:subs={pub.get_subscription_count()}'
                for pub in self.dg3f_m_traj_pubs
            )
            self.get_logger().info(f'waiting DG3F-M trajectory subscriber... ({topic_states})')
            time.sleep(0.5)

    def initialize_robot(self) -> None:
        if self.use_dobot_mock:
            self.get_logger().info('Skip CR5 enable/speed setup in mock mode.')
            return

        enable_req = EnableRobot.Request()
        enable_req.load = 0.0
        enable_res = self._call_service(
            self.enable_robot_client,
            enable_req,
            '/dobot_bringup_v3/srv/EnableRobot',
        )
        self.get_logger().info(f'EnableRobot result: {enable_res.res}')

        speed_req = SpeedFactor.Request()
        speed_req.ratio = self.speed_ratio
        speed_res = self._call_service(
            self.speed_factor_client,
            speed_req,
            '/dobot_bringup_v3/srv/SpeedFactor',
        )
        self.get_logger().info(f'SpeedFactor({self.speed_ratio}) result: {speed_res.res}')

    def publish_gripper(self, positions: List[float]) -> None:
        msg = JointTrajectory()
        msg.joint_names = self.dg3f_m_joint_names

        point = JointTrajectoryPoint()
        point.positions = positions

        sec = int(self.gripper_traj_sec)
        nanosec = int((self.gripper_traj_sec - sec) * 1e9)
        point.time_from_start = Duration(sec=sec, nanosec=nanosec)

        msg.points = [point]
        for pub in self.dg3f_m_traj_pubs:
            pub.publish(msg)

    def move_cr5(self, pose: List[float]) -> int:
        if self.use_dobot_mock:
            self.get_logger().info(f'[CR5 mock] MovJ pose={pose}')
            return 0

        req = MovJ.Request()
        req.x = pose[0]
        req.y = pose[1]
        req.z = pose[2]
        req.rx = pose[3]
        req.ry = pose[4]
        req.rz = pose[5]
        req.param_value = []
        res = self._call_service(self.movj_client, req, '/dobot_bringup_v3/srv/MovJ')
        return int(res.res)

    def sync_cr5(self) -> int:
        if self.use_dobot_mock:
            time.sleep(self.dobot_mock_move_sec)
            return 0

        req = Sync.Request()
        res = self._call_service(self.sync_client, req, '/dobot_bringup_v3/srv/Sync')
        return int(res.res)

    def run_forever(self) -> None:
        self.wait_interfaces()
        self.initialize_robot()

        while rclpy.ok():
            self.publish_gripper(self.gripper_open_positions)
            result_a = self.move_cr5(self.pose_a)
            sync_a = self.sync_cr5()
            self.get_logger().info(f'pose_a result={result_a}, sync={sync_a}')
            time.sleep(self.loop_wait_sec)

            self.publish_gripper(self.gripper_close_positions)
            result_b = self.move_cr5(self.pose_b)
            sync_b = self.sync_cr5()
            self.get_logger().info(f'pose_b result={result_b}, sync={sync_b}')
            time.sleep(self.loop_wait_sec)


def main(args=None) -> None:
    rclpy.init(args=args)
    node = Cr5Dg3fMContinuousCell()
    try:
        node.run_forever()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
