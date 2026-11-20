#!/usr/bin/env python3
"""
RH6 双手控制 Launch 文件

该文件用于同时启动左右两只手的控制节点，每个手使用独立的CAN接口和ROS命名空间。

使用方法:
    ros2 launch rh6_ctrl BothHands.launch.py
    
    或者指定CAN接口:
    ros2 launch rh6_ctrl BothHands.launch.py left_can:=can0 right_can:=can1

话题映射:
    - 左手: /rh6_left/ryhand6_cmd (订阅), /rh6_left/ryhand6_status (发布)
    - 右手: /rh6_right/ryhand6_cmd (订阅), /rh6_right/ryhand6_status (发布)

服务映射:
    - 左手: /rh6_left/left/rh6_fk, /rh6_left/left/rh6_ik
    - 右手: /rh6_right/right/rh6_fk, /rh6_right/right/rh6_ik
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, LogInfo
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    # 声明启动参数
    left_can_arg = DeclareLaunchArgument(
        'left_can',
        default_value='can0',
        description='左手使用的CAN接口名称'
    )
    
    right_can_arg = DeclareLaunchArgument(
        'right_can',
        default_value='can1',
        description='右手使用的CAN接口名称'
    )
    
    left_namespace_arg = DeclareLaunchArgument(
        'left_namespace',
        default_value='rh6_left',
        description='左手节点的命名空间'
    )
    
    right_namespace_arg = DeclareLaunchArgument(
        'right_namespace',
        default_value='rh6_right',
        description='右手节点的命名空间'
    )
    
    left_node_name_arg = DeclareLaunchArgument(
        'left_node_name',
        default_value='left_hand',
        description='左手节点的名称'
    )
    
    right_node_name_arg = DeclareLaunchArgument(
        'right_node_name',
        default_value='right_hand',
        description='右手节点的名称'
    )
    
    control_type_arg = DeclareLaunchArgument(
        'control_type',
        default_value='normal',
        description='控制模式: normal 或 disabled'
    )
    
    # 左手节点
    left_hand_node = Node(
        package='rh6_ctrl',
        executable='rh_ctrl',
        namespace=LaunchConfiguration('left_namespace'),
        name=LaunchConfiguration('left_node_name'),
        output='screen',
        arguments=[LaunchConfiguration('left_can')],
        parameters=[{
            'control_type': LaunchConfiguration('control_type'),
            'ryhand_pub_topic_name': 'ryhand6_status',
            'ryhand_sub_topic_name': 'ryhand6_cmd',
        }],
        remappings=[
            # 如果需要，可以在这里重新映射话题
        ]
    )
    
    # 右手节点
    right_hand_node = Node(
        package='rh6_ctrl',
        executable='rh_ctrl',
        namespace=LaunchConfiguration('right_namespace'),
        name=LaunchConfiguration('right_node_name'),
        output='screen',
        arguments=[LaunchConfiguration('right_can')],
        parameters=[{
            'control_type': LaunchConfiguration('control_type'),
            'ryhand_pub_topic_name': 'ryhand6_status',
            'ryhand_sub_topic_name': 'ryhand6_cmd',
        }],
        remappings=[
            # 如果需要，可以在这里重新映射话题
        ]
    )
    
    # 信息输出
    info_action = LogInfo(
        msg=['启动双手控制节点: 左手=', LaunchConfiguration('left_can'),
             ', 右手=', LaunchConfiguration('right_can')]
    )
    
    return LaunchDescription([
        # 参数声明
        left_can_arg,
        right_can_arg,
        left_namespace_arg,
        right_namespace_arg,
        left_node_name_arg,
        right_node_name_arg,
        control_type_arg,
        
        # 信息输出
        info_action,
        
        # 节点启动
        left_hand_node,
        right_hand_node,
    ])