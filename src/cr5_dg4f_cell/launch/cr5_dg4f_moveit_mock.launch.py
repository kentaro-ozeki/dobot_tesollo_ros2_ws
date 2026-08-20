from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare

from pathlib import Path


def generate_launch_description():
    use_joint_state_publisher_gui_arg = DeclareLaunchArgument(
        'use_joint_state_publisher_gui',
        default_value='true',
        description='Publish /joint_states from GUI when hardware is not connected.',
    )
    allow_trajectory_execution_arg = DeclareLaunchArgument(
        'allow_trajectory_execution',
        default_value='false',
        description='false: planning only, true: execution enabled.',
    )
    use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value='false',
        description='Use wall clock for hardware-free MoveIt demonstration.',
    )
    mount_xyz_arg = DeclareLaunchArgument(
        'mount_xyz',
        default_value='0 0.105 0',
        description='DG4F mount xyz in Link5 frame (J6 root).',
    )
    mount_rpy_arg = DeclareLaunchArgument(
        'mount_rpy',
        default_value='-1.5708 0 0',
        description='DG4F mount rpy in Link5 frame (J6 root).',
    )

    rviz_config = PathJoinSubstitution(
        [FindPackageShare('cr5_dg4f_cell'), 'config', 'moveit.rviz']
    )

    moveit_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution(
                [FindPackageShare('cr5_moveit'), 'launch', 'dobot_moveit_dg4f.launch.py']
            )
        ),
        launch_arguments={
            'use_joint_state_publisher_gui': LaunchConfiguration('use_joint_state_publisher_gui'),
            'allow_trajectory_execution': LaunchConfiguration('allow_trajectory_execution'),
            'use_sim_time': LaunchConfiguration('use_sim_time'),
            'mount_xyz': LaunchConfiguration('mount_xyz'),
            'mount_rpy': LaunchConfiguration('mount_rpy'),
            'rviz_config': rviz_config,
        }.items(),
    )

    return LaunchDescription([
        use_joint_state_publisher_gui_arg,
        allow_trajectory_execution_arg,
        use_sim_time_arg,
        mount_xyz_arg,
        mount_rpy_arg,
        moveit_launch,
    ])
