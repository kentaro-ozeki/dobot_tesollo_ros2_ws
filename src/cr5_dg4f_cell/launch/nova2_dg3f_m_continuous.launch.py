from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    return LaunchDescription([
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                PathJoinSubstitution(
                    [FindPackageShare('cr5_dg4f_cell'), 'launch', 'cr5_dg3f_m_continuous.launch.py']
                )
            ),
            launch_arguments={
                'dobot_type': 'nova2',
            }.items(),
        ),
    ])
