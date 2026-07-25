import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource

from launch_ros.actions import Node

def generate_launch_description():

    # Include the robot_state_publisher launch file, provided by our own package. Force sim time to be enabled
    rsp_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([os.path.join(
            get_package_share_directory('my_bot'),
            'launch',
            'rsp.launch.py'
        )]), launch_arguments={'use_sim_time': 'true'}.items() # this enables sim time synchronization for the robot_state_publisher and Gazebo
    )

    # Specify world file, include the Gazebo launch file, provided by the gazebo_ros package
    world_path = os.path.join(
        get_package_share_directory('my_bot'),  # ← Change to your package name
        'worlds',                               # recommended folder
        'world.sdf'
    )

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(
                get_package_share_directory('ros_gz_sim'),
                'launch',
                'gz_sim.launch.py'
            )
        ]),
        launch_arguments={
            'gz_args': [world_path, ' -r -v 4']   # Best practice: list format
        }.items()
    )

    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            '/cmd_vel@geometry_msgs/msg/Twist@gz.msgs.Twist',
            '/odom@nav_msgs/msg/Odometry@gz.msgs.Odometry',
            '/tf@tf2_msgs/msg/TFMessage@gz.msgs.Pose_V',
            '/scan@sensor_msgs/msg/LaserScan@gz.msgs.LaserScan',

            # RGB Camera (this one works)
            '/camera@sensor_msgs/msg/Image@gz.msgs.Image',
            # '/camera/points@sensor_msgs/msg/PointCloud2@gz.msgs.PointCloudPacked',

            # # Depth Camera
            # '/camera/depth/image_raw@sensor_msgs/msg/Image@gz.msgs.Image',
            # '/camera/depth/camera_info@sensor_msgs/msg/CameraInfo@gz.msgs.CameraInfo',
            # '/camera/depth/points@sensor_msgs/msg/PointCloud2@gz.msgs.PointCloudPacked',
        ],
        output='screen'
    )

    # Create a node for spwaning the robot in Gazebo
    spawn_robot = Node(
        package="ros_gz_sim",
        executable="create",
        arguments=[
            "-topic", "robot_description",
            "-name", "my_robot"
        ],
        output="screen"
    )

    # Publish non-fixed joints to joint_states topic
    joint_state_broadcaster_spawner = Node(
        package="joint_state_publisher",
        executable="joint_state_publisher",
        name="joint_state_publisher",
        output="screen"
    )

    # Launch!
    return LaunchDescription([
        rsp_launch,
        gazebo,
        spawn_robot,
        bridge,
        joint_state_broadcaster_spawner
    ])