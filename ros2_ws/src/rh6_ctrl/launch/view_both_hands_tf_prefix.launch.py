"""Launch file to visualize both RH6 hands with TF prefix in RViz2."""

import os
from typing import List

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def _load_urdf(model_path: str) -> str:
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"URDF file not found: {model_path}")
    with open(model_path, "r", encoding="utf-8") as urdf_file:
        return urdf_file.read()


def _launch_setup(context, pkg_share: str, *args, **kwargs) -> List[Node]:
    use_sim_time = LaunchConfiguration("use_sim_time").perform(context).lower() == "true"
    rviz_config_path = LaunchConfiguration("rviz_config").perform(context)

    # Load left hand URDF (ruihand6z)
    left_hand_path = os.path.join(pkg_share, "urdf", "ruihand6z.urdf")
    left_hand_description = _load_urdf(left_hand_path)

    # Load right hand URDF (ruihand6y)
    right_hand_path = os.path.join(pkg_share, "urdf", "ruihand6y.urdf")
    right_hand_description = _load_urdf(right_hand_path)

    nodes: List[Node] = []

    # Left hand robot state publisher with TF prefix
    nodes.append(
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            name="left_hand_state_publisher",
            parameters=[
                {"robot_description": left_hand_description},
                {"use_sim_time": use_sim_time},
                {"frame_prefix": "left_hand_"},
            ],
            output="screen",
        )
    )

    # Right hand robot state publisher with TF prefix
    nodes.append(
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            name="right_hand_state_publisher",
            parameters=[
                {"robot_description": right_hand_description},
                {"use_sim_time": use_sim_time},
                {"frame_prefix": "right_hand_"},
            ],
            output="screen",
        )
    )

    # Joint state publisher for left hand
    nodes.append(
        Node(
            package="joint_state_publisher_gui",
            executable="joint_state_publisher_gui",
            name="left_hand_jsp_gui",
            parameters=[{"source_list": ["left_hand_joint_states"]}],
            remappings=[("joint_states", "left_hand_joint_states")],
        )
    )

    # Joint state publisher for right hand
    nodes.append(
        Node(
            package="joint_state_publisher_gui",
            executable="joint_state_publisher_gui",
            name="right_hand_jsp_gui",
            parameters=[{"source_list": ["right_hand_joint_states"]}],
            remappings=[("joint_states", "right_hand_joint_states")],
        )
    )

    # RViz2
    rviz_arguments: List[str] = []
    if rviz_config_path:
        rviz_arguments = ["-d", rviz_config_path]

    nodes.append(
        Node(
            package="rviz2",
            executable="rviz2",
            name="rviz2",
            arguments=rviz_arguments,
            output="screen",
        )
    )

    return nodes


def generate_launch_description() -> LaunchDescription:
    pkg_share = get_package_share_directory("rh6_ctrl")

    return LaunchDescription(
        [
            DeclareLaunchArgument(
                "rviz_config",
                default_value="",
                description="Optional: RViz2 configuration file (.rviz) absolute path",
            ),
            DeclareLaunchArgument(
                "use_sim_time",
                default_value="false",
                description="Whether to use simulation time (use_sim_time)",
            ),
            OpaqueFunction(function=_launch_setup, kwargs={"pkg_share": pkg_share}),
        ]
    )
