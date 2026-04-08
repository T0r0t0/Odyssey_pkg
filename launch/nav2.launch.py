from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument, GroupAction, TimerAction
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

    nav2_bringup_dir = get_package_share_directory('nav2_bringup')
    
    params_file = os.path.join(
        pkg_path,
        'config',
        'nav2_params.yaml'
    )

    # Define your Nav2 launch
    nav2_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(nav2_bringup_dir,
                'launch',
                'navigation_launch.py'
            )
        ),
        launch_arguments={
            'params_file': params_file,
            'use_sim_time': 'True',
        }.items()
    )

    delayed_nav2_launch = TimerAction(
        period=10.0,
        actions=[nav2_launch]
    )

    ld.add_action(delayed_nav2_launch)

    # Launch them all!
    return ld