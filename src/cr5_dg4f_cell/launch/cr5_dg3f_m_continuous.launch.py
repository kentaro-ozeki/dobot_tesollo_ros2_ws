from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable
from launch.conditions import IfCondition, UnlessCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare
from launch_ros.actions import Node


def generate_launch_description():
    dobot_type_arg = DeclareLaunchArgument(
        'dobot_type',
        default_value='cr5',
        description='DOBOT arm type for dobot_bringup_v3 (cr5, nova2, nova5, ...).',
    )
    dobot_ip_arg = DeclareLaunchArgument(
        'dobot_ip',
        default_value='192.168.5.1',
        description='DOBOT controller IP address',
    )
    dg3f_m_ip_arg = DeclareLaunchArgument(
        'dg3f_m_ip',
        default_value='169.254.186.72',
        description='DG3F-M controller IP address',
    )
    dg3f_m_port_arg = DeclareLaunchArgument(
        'dg3f_m_port',
        default_value='502',
        description='DG3F-M controller port',
    )
    speed_ratio_arg = DeclareLaunchArgument(
        'speed_ratio',
        default_value='20',
        description='DOBOT speed ratio (0-100)',
    )
    use_dobot_mock_arg = DeclareLaunchArgument(
        'use_dobot_mock',
        default_value='false',
        description='true: run without DOBOT hardware connection',
    )
    dobot_mock_move_sec_arg = DeclareLaunchArgument(
        'dobot_mock_move_sec',
        default_value='1.0',
        description='mock DOBOT move duration in seconds',
    )
    use_dg3f_m_mock_arg = DeclareLaunchArgument(
        'use_dg3f_m_mock',
        default_value='false',
        description='true: use dg3f_m mock controller, false: use real DG3F-M driver',
    )
    relay_joint_states_arg = DeclareLaunchArgument(
        'relay_dg3f_m_joint_states',
        default_value='true',
        description='relay /dg3f_m/joint_states to /joint_states for combined robot visualization',
    )
    dg3f_m_controller_name_arg = DeclareLaunchArgument(
        'dg3f_m_controller_name',
        default_value='dg3f_m_controller',
        description='DG3F-M joint_trajectory controller name',
    )

    set_dobot_type = SetEnvironmentVariable(
        name='DOBOT_TYPE',
        value=LaunchConfiguration('dobot_type'),
        condition=UnlessCondition(LaunchConfiguration('use_dobot_mock')),
    )
    set_dobot_ip = SetEnvironmentVariable(
        name='IP_address',
        value=LaunchConfiguration('dobot_ip'),
        condition=UnlessCondition(LaunchConfiguration('use_dobot_mock')),
    )

    dobot_bringup_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution(
                [FindPackageShare('dobot_bringup_v3'), 'launch', 'dobot_bringup_ros2.launch.py']
            )
        ),
        condition=UnlessCondition(LaunchConfiguration('use_dobot_mock')),
    )

    dg3f_m_driver_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution(
                [FindPackageShare('dg3f_m_driver'), 'launch', 'dg3f_m_driver.launch.py']
            )
        ),
        condition=UnlessCondition(LaunchConfiguration('use_dg3f_m_mock')),
        launch_arguments={
            'delto_ip': LaunchConfiguration('dg3f_m_ip'),
            'delto_port': LaunchConfiguration('dg3f_m_port'),
            'fingertip_sensor': 'false',
            'ft_broadcaster': 'false',
            'io': 'false',
        }.items(),
    )
    dg3f_m_mock_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution(
                [FindPackageShare('dg3f_m_driver'), 'launch', 'dg3f_m_mock.launch.py']
            )
        ),
        condition=IfCondition(LaunchConfiguration('use_dg3f_m_mock')),
    )

    joint_state_relay_node = Node(
        package='cr5_dg4f_cell',
        executable='joint_state_relay',
        output='screen',
        condition=IfCondition(LaunchConfiguration('relay_dg3f_m_joint_states')),
        parameters=[
            {'input_topic': '/dg3f_m/joint_states'},
            {'output_topic': '/joint_states'},
        ],
    )

    continuous_node = Node(
        package='cr5_dg4f_cell',
        executable='continuous_cell_dg3f_m',
        output='screen',
        parameters=[
            {'use_dobot_mock': LaunchConfiguration('use_dobot_mock')},
            {'dobot_mock_move_sec': LaunchConfiguration('dobot_mock_move_sec')},
            {'speed_ratio': LaunchConfiguration('speed_ratio')},
            {'dg3f_m_controller_name': LaunchConfiguration('dg3f_m_controller_name')},
        ],
    )

    return LaunchDescription([
        dobot_type_arg,
        dobot_ip_arg,
        dg3f_m_ip_arg,
        dg3f_m_port_arg,
        speed_ratio_arg,
        use_dobot_mock_arg,
        dobot_mock_move_sec_arg,
        use_dg3f_m_mock_arg,
        relay_joint_states_arg,
        dg3f_m_controller_name_arg,
        set_dobot_type,
        set_dobot_ip,
        dobot_bringup_launch,
        dg3f_m_driver_launch,
        dg3f_m_mock_launch,
        joint_state_relay_node,
        continuous_node,
    ])
