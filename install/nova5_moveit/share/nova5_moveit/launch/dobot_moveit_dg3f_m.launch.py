import os

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

from moveit_configs_utils import MoveItConfigsBuilder
from moveit_configs_utils.launch_utils import DeclareBooleanLaunchArg, add_debuggable_node


def generate_launch_description():
    mount_xyz = LaunchConfiguration('mount_xyz')
    mount_rpy = LaunchConfiguration('mount_rpy')
    moveit_config = (
        MoveItConfigsBuilder('nova5_robot', package_name='nova5_moveit')
        .robot_description(
            file_path='config/nova5_dg3f_m_robot.urdf.xacro',
            mappings={
                'mount_xyz': mount_xyz,
                'mount_rpy': mount_rpy,
            },
        )
        .robot_description_semantic(file_path='config/nova5_dg3f_m.srdf')
        .to_moveit_configs()
    )

    ld = LaunchDescription()
    ld.add_action(
        DeclareLaunchArgument(
            'mount_xyz',
            default_value='0 0.088328 0',
            description='DG3F-M mount xyz in Link5 frame (J6 root).',
        )
    )
    ld.add_action(
        DeclareLaunchArgument(
            'mount_rpy',
            default_value='-1.5708 0 0',
            description='DG3F-M mount rpy in Link5 frame (J6 root).',
        )
    )
    ld.add_action(DeclareLaunchArgument('use_sim_time', default_value='false'))
    ld.add_action(DeclareBooleanLaunchArg('use_joint_state_publisher_gui', default_value=False))
    _generate_joint_state_publisher_launch(ld)
    _generate_rsp_launch(ld, moveit_config)
    _generate_move_group_launch(ld, moveit_config)
    _generate_moveit_rviz_launch(ld, moveit_config)
    return ld


def _generate_joint_state_publisher_launch(ld):
    joint_state_publisher_gui_node = Node(
        package='joint_state_publisher_gui',
        executable='joint_state_publisher_gui',
        name='joint_state_publisher_gui',
        output='screen',
        condition=IfCondition(LaunchConfiguration('use_joint_state_publisher_gui')),
        parameters=[
            {'use_sim_time': LaunchConfiguration('use_sim_time')},
        ],
    )
    ld.add_action(joint_state_publisher_gui_node)


def _generate_rsp_launch(ld, moveit_config):
    ld.add_action(DeclareLaunchArgument('publish_frequency', default_value='15.0'))

    rsp_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        respawn=True,
        output='screen',
        parameters=[
            moveit_config.robot_description,
            {
                'publish_frequency': LaunchConfiguration('publish_frequency'),
                'use_sim_time': LaunchConfiguration('use_sim_time'),
            },
        ],
    )
    ld.add_action(rsp_node)


def _generate_move_group_launch(ld, moveit_config):
    ld.add_action(DeclareBooleanLaunchArg('debug', default_value=False))
    ld.add_action(DeclareBooleanLaunchArg('allow_trajectory_execution', default_value=True))
    ld.add_action(DeclareBooleanLaunchArg('publish_monitored_planning_scene', default_value=True))
    ld.add_action(
        DeclareLaunchArgument(
            'capabilities',
            default_value=moveit_config.move_group_capabilities['capabilities'],
        )
    )
    ld.add_action(
        DeclareLaunchArgument(
            'disable_capabilities',
            default_value=moveit_config.move_group_capabilities['disable_capabilities'],
        )
    )
    ld.add_action(DeclareBooleanLaunchArg('monitor_dynamics', default_value=False))

    should_publish = LaunchConfiguration('publish_monitored_planning_scene')

    move_group_configuration = {
        'use_sim_time': LaunchConfiguration('use_sim_time'),
        'publish_robot_description_semantic': True,
        'allow_trajectory_execution': LaunchConfiguration('allow_trajectory_execution'),
        'capabilities': ParameterValue(LaunchConfiguration('capabilities'), value_type=str),
        'disable_capabilities': ParameterValue(LaunchConfiguration('disable_capabilities'), value_type=str),
        'publish_planning_scene': should_publish,
        'publish_geometry_updates': should_publish,
        'publish_state_updates': should_publish,
        'publish_transforms_updates': should_publish,
        'monitor_dynamics': LaunchConfiguration('monitor_dynamics'),
    }

    move_group_params = [moveit_config.to_dict(), move_group_configuration]

    add_debuggable_node(
        ld,
        package='moveit_ros_move_group',
        executable='move_group',
        commands_file=str(moveit_config.package_path / 'launch' / 'gdb_settings.gdb'),
        output='screen',
        parameters=move_group_params,
        extra_debug_args=['--debug'],
        additional_env={'DISPLAY': os.environ.get('DISPLAY', ':0')},
    )


def _generate_moveit_rviz_launch(ld, moveit_config):
    ld.add_action(DeclareBooleanLaunchArg('debug', default_value=False))
    ld.add_action(
        DeclareLaunchArgument(
            'rviz_config',
            default_value=str(moveit_config.package_path / 'config/moveit.rviz'),
        )
    )

    rviz_parameters = [
        moveit_config.planning_pipelines,
        moveit_config.robot_description_kinematics,
        {'use_sim_time': LaunchConfiguration('use_sim_time')},
    ]

    add_debuggable_node(
        ld,
        package='rviz2',
        executable='rviz2',
        output='log',
        respawn=False,
        arguments=['-d', LaunchConfiguration('rviz_config')],
        parameters=rviz_parameters,
    )
