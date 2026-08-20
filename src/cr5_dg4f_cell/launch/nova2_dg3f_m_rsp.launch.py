from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import Command, FindExecutable, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    use_gazebo_model_arg = DeclareLaunchArgument(
        'use_gazebo_model',
        default_value='false',
        description='true: use CRA Gazebo model, false: use dobot_rviz model',
    )
    mount_xyz_arg = DeclareLaunchArgument('mount_xyz', default_value='0 0.088004 0')
    mount_rpy_arg = DeclareLaunchArgument('mount_rpy', default_value='-1.5708 0 0')

    xacro_file = PathJoinSubstitution(
        [FindPackageShare('cr5_dg4f_cell'), 'urdf', 'nova2_dg3f_m.urdf.xacro']
    )

    robot_description_content = Command([
        PathJoinSubstitution([FindExecutable(name='xacro')]),
        ' ',
        xacro_file,
        ' use_gazebo_model:=',
        LaunchConfiguration('use_gazebo_model'),
        ' mount_xyz:=',
        '"',
        LaunchConfiguration('mount_xyz'),
        '"',
        ' mount_rpy:=',
        '"',
        LaunchConfiguration('mount_rpy'),
        '"',
    ])

    node_robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_description_content}],
    )

    return LaunchDescription([
        use_gazebo_model_arg,
        mount_xyz_arg,
        mount_rpy_arg,
        node_robot_state_publisher,
    ])
