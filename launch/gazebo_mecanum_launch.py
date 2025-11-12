from launch import LaunchDescription
from launch.actions import TimerAction, ExecuteProcess
from launch_ros.actions import Node

def generate_launch_description():
    # === Paths ===
    table_file_path = '/home/samaijie/table.world'
    urdf_file_path = '/home/samaijie/rbkairos.urdf'

    # === โหลด URDF ===
    with open(urdf_file_path, 'r') as urdf_file:
        robot_description_content = urdf_file.read()
    robot_description_param = {'robot_description': robot_description_content}

    # === เปิด Gazebo กับ world ===
    start_gazebo_cmd = ExecuteProcess(
        cmd=['gz', 'sim', '-r', table_file_path],   # ใช้ตัวแปร world_file_path
        output='screen'
    )

    # === Spawn robot เข้า Gazebo ===
    spawn_robot_model = TimerAction(
        period=5.0,
        actions=[
            Node(
                package='ros_gz_sim',
                executable='create',
                arguments=[
                    '-string', robot_description_content,
                    '-name', 'test_robot',
                    '-x', '0.0', '-y', '0.0', '-z', '0.1'
                ],
                parameters=[{'use_sim_time': True}],
                output='screen'
            )
        ]
    )



    # === Robot State Publisher ===
    robot_state_publisher = TimerAction(
        period=6.0,
        actions=[
            Node(
                package='robot_state_publisher',
                executable='robot_state_publisher',
                parameters=[
                    robot_description_param,
                    {'use_sim_time': True}
                ],
                output='screen'
            )
        ]
    )
    robot_joint_state_broadcaster = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['joint_state_broadcaster', '--controller-manager', '/controller_manager'],
        output='screen'
    )

    # diff_drive_controller = Node(
    #     package='controller_manager',
    #     executable='spawner',
    #     name='diff_drive_controller',
    #     arguments=['diff_drive_controller', '--controller-manager', '/controller_manager'],
    #     output='screen'
    # )


    mecanum_drive_controller = Node(
        package='controller_manager',
        executable='spawner',
        name='mecanum_drive_controller',
        arguments=['mecanum_drive_controller', '--controller-manager', '/controller_manager'],
        output='screen'
    )

    static_tf_odom_base_footprint = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='static_tf_pub',
        arguments=['0', '0', '0', '0', '0', '0', 'odom', 'base_footprint']
    )

    static_tf_map_odom = Node (
        package='tf2_ros',
        executable='static_transform_publisher',
        name='static_transform_publisher_map_to_odom',
        arguments=['0', '0', '0', '0', '0', '0', 'map', 'odom']
    )

    # === Clock bridge (GZ -> ROS 2) ===
    clock_bridge_node = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='clock_bridge',  # <-- Add unique name
        arguments=[
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
        ],
        output='screen'
    )

    # Bridge for the laser scanners
    laser_bridge_node = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='laser_bridge',
        arguments=[
            '/front_laser_lidar/scan@sensor_msgs/msg/LaserScan@gz.msgs.LaserScan',
        ],
        remappings=[
            ('/front_laser_lidar/scan', '/scan')
        ],
        output='screen'
    )



    # === Launch Description ===
    return LaunchDescription([
        start_gazebo_cmd,
        spawn_robot_model,
        clock_bridge_node,
        robot_state_publisher,
        robot_joint_state_broadcaster,
        mecanum_drive_controller,
        static_tf_odom_base_footprint,
        static_tf_map_odom,
        laser_bridge_node,
    ])
