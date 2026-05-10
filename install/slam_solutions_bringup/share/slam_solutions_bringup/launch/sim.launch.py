import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node, SetParameter

import xacro

def generate_launch_description():

    # Package Directories
    pkg_gazebo_ros = get_package_share_directory('gazebo_ros')
    pkg_slam_solutions_description = get_package_share_directory('slam_solutions_description')
    pkg_slam_solutions_gazebo = get_package_share_directory('slam_solutions_gazebo')

    # Files
    world_file = os.path.join(pkg_slam_solutions_gazebo, 'worlds', 'indoor.world')
    xacro_file = os.path.join(pkg_slam_solutions_description, 'urdf', 'robot.urdf.xacro')
    rviz_config_file = os.path.join(pkg_slam_solutions_description, 'rviz', 'urdf_config.rviz')

    # Robot Description
    robot_description_config = xacro.process_file(xacro_file)
    robot_description = {'robot_description': robot_description_config.toxml()}
    
    # Nodes
    node_robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[robot_description]
    )

    # Gazebo Server
    gzserver_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_gazebo_ros, 'launch', 'gzserver.launch.py')
        ),
        launch_arguments={'world': world_file}.items()
    )

    # Gazebo Client
    gzclient_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_gazebo_ros, 'launch', 'gzclient.launch.py')
        )
    )

    # Spawn Robot
    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-topic', 'robot_description',
                   '-entity', 'slam_solutions_robot',
                   '-x', '0', '-y', '0', '-z', '0.0'],
        output='screen',
        parameters=[{"use_sim_time": True}]
    )

    # RViz2
    rviz2_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config_file]
    )

    return LaunchDescription([
        # Force sim time for ALL nodes in this launch
        SetParameter(name='use_sim_time', value=True),
        
        gzserver_cmd,
        gzclient_cmd,
        node_robot_state_publisher,
        spawn_entity,
        rviz2_node
    ])
