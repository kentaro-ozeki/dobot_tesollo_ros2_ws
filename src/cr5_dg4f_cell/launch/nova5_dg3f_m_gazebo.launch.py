from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, FindExecutable, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    mount_xyz_arg = DeclareLaunchArgument('mount_xyz', default_value='0 0.088328 0')
    mount_rpy_arg = DeclareLaunchArgument('mount_rpy', default_value='-1.5708 0 0')

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([FindPackageShare('gazebo_ros'), 'launch', 'gazebo.launch.py'])
        )
    )

    xacro_file = PathJoinSubstitution(
        [FindPackageShare('cr5_dg4f_cell'), 'urdf', 'nova5_dg3f_m.urdf.xacro']
    )

    robot_description_content = Command([
        PathJoinSubstitution([FindExecutable(name='xacro')]),
        ' ',
        xacro_file,
        ' use_gazebo_model:=true',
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
        parameters=[
            {'use_sim_time': True},
            {'robot_description': robot_description_content},
        ],
    )

    node_robot_description_topic = Node(
        package='cr5_dg4f_cell',
        executable='robot_description_topic',
        output='screen',
        parameters=[{'robot_description': robot_description_content}],
    )

    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=[
            '-entity', 'nova5_dg3f_m',
            '-topic', 'robot_description',
            '-x', '0.0',
            '-y', '0.0',
            '-z', '0.03',
        ],
        output='screen',
    )

    return LaunchDescription([
        mount_xyz_arg,
        mount_rpy_arg,
        gazebo,
        node_robot_state_publisher,
        node_robot_description_topic,
        spawn_entity,
    ])
