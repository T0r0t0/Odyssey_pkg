from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument, GroupAction
from launch.conditions import IfCondition

import os
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare
from launch_ros.actions import Node
from launch.actions import ExecuteProcess

from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    pkg_path = get_package_share_directory("odyssey")

    ld = LaunchDescription()

    ld.add_action(DeclareLaunchArgument('use_sim',default_value='False'))
    ld.add_action(DeclareLaunchArgument('use_rviz',default_value='True'))
    ld.add_action(DeclareLaunchArgument('use_slam',default_value='True'))

    use_sim = LaunchConfiguration('use_sim')
    use_rviz = LaunchConfiguration('use_rviz')
    use_slam = LaunchConfiguration('use_slam')

    # Gazebo
    ld.add_action(
        GroupAction(
            actions=[
                IncludeLaunchDescription(
                    PythonLaunchDescriptionSource(
                        PathJoinSubstitution([
                            FindPackageShare("gr_description"),
                            "launch",
                            "ign_gazebo.launch.py"
                        ])
                    )
                )
            ],
            condition=IfCondition(use_sim)
        )
    )

    # SLam toolbox_launch
    ld.add_action(
        GroupAction(
            actions=[
                IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                        os.path.join(get_package_share_directory('slam_toolbox'),
                            'launch',
                            'online_async_launch.py'
                        )
                    ),
                    launch_arguments={
                        'slam_params_file': os.path.join(pkg_path, 'config','mapper_params_online_async.yaml'),
                        'use_sim_time': 'True',
                    }.items()
                )
            ],
            condition=IfCondition(use_slam)
        )
    )

    ld.add_action(ExecuteProcess(
            cmd=["xterm", "-e", "ros2", "run", "teleop_twist_keyboard", "teleop_twist_keyboard", '--ros-args', '-r', '/cmd_vel:=/cmd_vel'],
            output="screen",
            shell=True
    ))

    # Rviz
    ld.add_action(
        GroupAction(
            actions=[
                IncludeLaunchDescription(
                    PythonLaunchDescriptionSource(
                        PathJoinSubstitution([
                            FindPackageShare("gr_description"),
                            "launch",
                            "rviz.launch.py"
                        ])
                    )
                )
            ],
            condition=IfCondition(use_rviz)
        )
    )

    # Launch them all!
    return ld