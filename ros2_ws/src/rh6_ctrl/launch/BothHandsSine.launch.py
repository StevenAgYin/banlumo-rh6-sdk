#!/usr/bin/env python3
"""
RH6 双手正弦运动测试 Launch 文件

该文件用于同时启动左右两只手的控制节点和正弦运动测试节点，
实现双手同步正弦运动测试。

使用方法:
    ros2 launch rh6_ctrl BothHandsSine.launch.py
    
    或者指定参数:
    ros2 launch rh6_ctrl BothHandsSine.launch.py \
        left_can:=can0 \
        right_can:=can1 \
        mode:=0

参数说明:
    - left_can: 左手CAN接口（默认: can0）
    - right_can: 右手CAN接口（默认: can1）
    - mode: 控制模式 0=原始模式, 1=关节角度模式（默认: 0）
    
注意：正弦波参数（振幅1500，周期10秒）已在代码中硬编码，如需修改请编辑rh6_test.cpp

话题映射:
    - 左手控制: /rh6_left/ryhand6_cmd → /rh6_left/ryhand6_status
    - 右手控制: /rh6_right/ryhand6_cmd → /rh6_right/ryhand6_status
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, LogInfo, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def create_test_node(context, namespace, node_name, lr_value):
    """创建测试节点的辅助函数"""
    mode_str = LaunchConfiguration('mode').perform(context)
    mode_int = int(mode_str) if mode_str else 0
    
    return Node(
        package='rh6_ctrl',
        executable='rh_test',
        namespace=namespace.perform(context),
        name=node_name,
        output='screen',
        parameters=[{
            'mode': mode_int,
            'lr': lr_value,
        }],
    )


def launch_setup(context, *args, **kwargs):
    """使用OpaqueFunction来在运行时解析参数"""
    left_test = create_test_node(
        context,
        LaunchConfiguration('left_namespace'),
        'left_test',
        0  # 左手
    )
    
    right_test = create_test_node(
        context,
        LaunchConfiguration('right_namespace'),
        'right_test',
        1  # 右手
    )
    
    return [
        left_test,
        right_test,
    ]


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
    
    control_type_arg = DeclareLaunchArgument(
        'control_type',
        default_value='normal',
        description='控制模式: normal 或 disabled'
    )
    
    mode_arg = DeclareLaunchArgument(
        'mode',
        default_value='0',
        description='测试节点控制模式: 0=原始模式, 1=关节角度模式'
    )
    
    # 左手控制节点
    left_hand_node = Node(
        package='rh6_ctrl',
        executable='rh_ctrl',
        namespace=LaunchConfiguration('left_namespace'),
        name='left_hand',
        output='screen',
        arguments=[LaunchConfiguration('left_can')],
        parameters=[{
            'control_type': LaunchConfiguration('control_type'),
            'ryhand_pub_topic_name': 'ryhand6_status',
            'ryhand_sub_topic_name': 'ryhand6_cmd',
        }],
    )
    
    # 右手控制节点
    right_hand_node = Node(
        package='rh6_ctrl',
        executable='rh_ctrl',
        namespace=LaunchConfiguration('right_namespace'),
        name='right_hand',
        output='screen',
        arguments=[LaunchConfiguration('right_can')],
        parameters=[{
            'control_type': LaunchConfiguration('control_type'),
            'ryhand_pub_topic_name': 'ryhand6_status',
            'ryhand_sub_topic_name': 'ryhand6_cmd',
        }],
    )
    
    # 使用OpaqueFunction来创建测试节点（在运行时解析参数类型）
    test_nodes_action = OpaqueFunction(function=launch_setup)
    
    # 信息输出
    info_action = LogInfo(
        msg=['启动双手正弦运动测试: 左手=', LaunchConfiguration('left_can'),
             ', 右手=', LaunchConfiguration('right_can'),
             ', 模式=', LaunchConfiguration('mode')]
    )
    
    return LaunchDescription([
        # 参数声明
        left_can_arg,
        right_can_arg,
        left_namespace_arg,
        right_namespace_arg,
        control_type_arg,
        mode_arg,
        
        # 信息输出
        info_action,
        
        # 控制节点
        left_hand_node,
        right_hand_node,
        
        # 测试节点（正弦运动）- 使用OpaqueFunction在运行时创建
        test_nodes_action,
    ])

