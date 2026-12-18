# hunter_sim — Hunter SE Gazebo Simulation
## Simulation World
### 0. HunterSE with autokit
**Sensors:** 
1. LiDAR: Robosense-32
2. Camera: Intel Realsense D435 and RGB Camera (Represent M3 Thermal Camera)
3. IMU：gazebo_imu
<center>
<img src="images/autokit_hunterse.png" width="30%">
</center>

### 1. Simulation World
<center>
<img src="images/6worlds.svg" width="70%">
</center>
<!-- <center class="half">
    <img src="images/city.png" width="200" height="200" /><img src="images/campus.png" width="200" height="200"/><img src="images/forest.png" width="200" height="200"/>
</center>
<center class="half">
    <img src="images/indoor.png" width="200" height="200"/><img src="images/tunnel.png" width="200" height="200"/><img src="images/garage.png" width="200" height="200"/>
</center> -->

**Controller:**
1. ackermann controller 
2. differential controller
## Compile
### 0. Clone the workspace

Install Git LFS before cloning. The simulation models are included in `src/hunter2_explorer/mesh`.

```bash
git lfs install
git clone git@github.com:imhujinchengsin/hunter_sim.git hunter_simulation
git -C hunter_simulation lfs pull
```

### 1. Build on host
**It is recommended to install on Melodic + Gazebo 9.4.0 and later**

0. download gazebo_models and modify the GAZEBO_MODEL_PATH in hunter2_explorer/package.xml

```bash
git clone https://github.com/osrf/gazebo_models.git
```

```xml
<!-- modify hunter2_explorer/package.xml -->
<export>
  <!-- path to models -->
  <!-- if you use docker to build -->
  <gazebo_ros gazebo_model_path="${prefix}/mesh:/home/user/gazebo_models"/>
  <!-- if you build on host -->
  <!-- <gazebo_ros gazebo_model_path="/path/to/gazebo_models:${prefix}/mesh"/> -->
</export>
```

1. Install the required ros package

```bash
sudo apt install -y ros-${ROS_DISTRO}-realsense2-description ros-${ROS_DISTRO}-velodyne-description ros-${ROS_DISTRO}-velodyne-gazebo-plugins
```

2. compile
```
catkin_make
```
### 2. Build using docker
#### 2.1 Pulling my image from Dockerhub
```bash
# if you build container on wsl2
docker-compose -f docker-compose.yml up
# if you build container on linux system
docker-compose -f docker-compose_server2 up
```
#### 2.2 Building an image manually
**Notice:** I built the docker on wsl2

- Build Image
```bash
# docker
cd hunter_simulation/docker
# build image 
. build.sh
```
- Mount container
```bash
# if you build container on wsl2
# modify the name of your image
docker-compose -f docker-compose.yml up
# if you build container on linux system
# modify the name of your image
docker-compose -f docker-compose_server2 up
```
## Launch
1. **ackermann controller and teb local planner**
```bash
docker exec -it hunter_simulation zsh
roslaunch hunter2_explorer multiple_simulated_city_teb.launch
```
2. older version: differential drive and dwa planner
```bash
# (older version) 
docker exec -it hunter_simulation zsh
roslaunch hunter2_explorer multiple_simulated_city.launch
```

## Update
**2023.08.02 Update: add new local planner `teb_local_planner`**
Debug details can be found in [teb_local_planner](#82-teb_local_planner)

**2023.08.01 Update: add ackermann controller**
- `steer_bot_hardware_gazebo` is used to load the joints of robot model and create virtual rear and steer joints. 
- `ackermann_steering_controller` is used to control the ackermann robot. 
- `joint_state_publisher` is used to publish the joint state of the robot.
```bash
# install dependencies
sudo apt install ros-${ROS_DISTRO}-ackermann-steering-controller
```
Debug details can be found in [(fixed)7. Ackermann Controller](#7-ackermann-controller)
```bash
# launch simulation world and robot with ackermann controller
# respective local planner and global planner are also launched (under development)
roslaunch hunter2_explorer single_simulated_city.launch
```

**2023.07.09 Update: Using `cmd_vel` to control three robots**
```bash
# Required dependencies
sudo apt update && sudo apt install python3-pip
pip3 install transforms3d numpy rospkg Pyyaml
# Run
roslaunch hunter2_explorer multiple_circle_move.launch
```
## Debug log
### 1. gazebo-gui crashed when load city.world in Noetic+Gazebo11
**Confilct in Noetic + Gazebo11: Too many confilcts in gazebo11, switch to Melodic+Gazebo9**
| Model | Confilct? | Model | Confilct? |
| :---   | :---:    | :---  | :---:     |
| city_terrian | No | school |       |
| Ocean | No | playground | No |
| Main road | No | hatchback_red | No |
| Sidewalk | No | bus | No |
| apartment | No | fast_food | No |
| oak_tree | No | truss_bridge | No |
| dumpster | No | thrift_shop | No |
| suv | No | post_office | No |
| hatchback_blue | No | fire_truck | No |
| postbox | No | fire_station | No |
| ranger_xp900 | No | gas_station | No |
| standing_person | No | sandy_path | No |
| osrf_first_office | No | **stop_light_post** | **Yes** |
| parking place | No | telephone_pole | No |
| pick_up | No | **lamp_post** | **Yes** (Possible) |
| pine_tree | No | **collapsed_industrial** | **Yes** |
| robocup_3Dsim_field | No | **drc_practice_angled_barrier** | **Yes** |
| robocup_3Dsim_goal | No | **powerplant** | **Yes** (too big...) |
| robocup_3Dsim_ball | No | **reactor** | **Yes** (too big...) |
| grey_wall | No | **Garden** | **Yes** |
| person_walking | No |  **tree_population** | **Yes** (too big...) |
| casual_female | No |
| house_1 | No |
| law_office | No |
| salon | No |
| mailbox | No |
### (fixed)2. ```libgazebo_ros_velodyne_gpu_laser.so``` cannot be loaded properly
The GPU problems reported in this issue have been solved with this pull request for the gazebo7 branch. The Gazebo versions from the ROS apt repository (7.0.0 for Kinetic, 9.0.0 for Melodic) do not have this fix. One solution is to pull up-to-date packages from the OSRF Gazebo apt repository. Another solution is to compile from source: http://gazebosim.org/tutorials?tut=install_from_source
- The GPU fix was added to gazebo9 in version 9.4.0
**Make sure your Gazebo version is 9.4.0 and later**

```bash
# Make sure you have removed the Ubuntu pre-compiled binaries before installing from source:
sudo apt-get remove '.*gazebo.*' '.*sdformat.*' '.*ignition-math.*' '.*ignition-msgs.*' '.*ignition-transport.*'
# 1. Setup your computer to accept software from packages.osrfoundation.org.
sudo sh -c 'echo "deb http://packages.osrfoundation.org/gazebo/ubuntu-stable `lsb_release -cs` main" > /etc/apt/sources.list.d/gazebo-stable.list'
# 2. Setup keys and update
sudo sh -c 'echo "deb http://packages.osrfoundation.org/gazebo/ubuntu-stable `lsb_release -cs` main" > /etc/apt/sources.list.d/gazebo-stable.list'
# reinstall gazebo-ros and related packages
sudo apt -y install ros-${ROS_DISTRO}-gazebo-ros \
    ros-${ROS_DISTRO}-gazebo-ros-control \
    ros-${ROS_DISTRO}-gazebo-plugins \
    ros-${ROS_DISTRO}-realsense2-description \
    ros-${ROS_DISTRO}-velodyne-description \
    ros-${ROS_DISTRO}-velodyne-gazebo-plugins
```
### (fixed)3. [Rosdep experienced an error: [Errno 13] Permission denied](https://github.com/ros-infrastructure/rosdep/issues/782)
```
sudo rosdep fix-permissions
```
### (fixed)4. Actor cannot be detected by LiDAR
Use ```CollisionActorPlugin.so``` to define the collision poperty of actor
**Now You See Me :)**
<img src="images/actor_collision.png" width="50%">

### (fixed)5. tf tree is broken due to the ros_plannar_move plugin
The ```<group ns="/robot_3">``` will add a prefix to the topics published within the group, but it will not modify the tf tree published by the plugin.
So we need to add prefix manually.
```xml
  <gazebo>
    <plugin name="object_controller" filename="libgazebo_ros_planar_move.so">
      <commandTopic>cmd_vel</commandTopic>
      <odometryTopic>odom</odometryTopic>
      <odometryFrame>$(arg robot_namespace)/odom</odometryFrame>
      <odometryRate>20.0</odometryRate>
      <robotBaseFrame>$(arg robot_namespace)/base_footprint</robotBaseFrame>
    </plugin>
  </gazebo>

  <gazebo>
    <plugin name="gazebo_ros_control" filename="libgazebo_ros_control.so">
        <robotNamespace>$(arg robot_namespace)</robotNamespace>
    </plugin>
  </gazebo>
```
<img src="images/tf_tree.png" width="100%">

### (fixed)6. 在wsl的docker上录制rosbag出现问题，原因不明：点云外部有个圆圈，无法跑定位算法。
**Reason:**`libgazebo_ros_openni_kinect.so` 对于点云topic的不正确发布造成的时间戳混乱，导致点云出现圆圈。跟docker，点云插件都没有关系
~~Update: 在我的laptop的docker中录制也会出现这样的现象，可能是因为docker和host的ubuntu和ros版本不匹配~~
**Solution:** 现在仿真中用`libgazebo_ros_camera.so`替代，现在可通行建图过程中点云表现正常
### 7. Ackermann Controller
**Problem:** The ackermann controller cannot be used in the simulation world. The world will crash.

**Solution:** Only specify the `base_frame_id` and `odom_id` in `ctrl_ackermann_steering_controller.yaml`, the joints of robot will be added the namespace automatically when loading the plugin `steer_bot_hardware_gazebo`.
**output when launching gazebo simulation**
- **正常的控制器加载输出：**
```bash
# loading steer_bot_hardware_gazebo
[ INFO] [1690797187.649311238, 785.500000000]: Loading gazebo_ros_control plugin
[ INFO] [1690797187.649394320, 785.500000000]: Starting gazebo_ros_control plugin in namespace: /
[ INFO] [1690797187.650007301, 785.500000000]: gazebo_ros_control plugin is waiting for model URDF in parameter [robot_description] on the ROS param server.
[ INFO] [1690797187.756551166, 785.500000000]: Registered joint 'front_steer_joint ' in the JointStateInterface
[ INFO] [1690797187.756758870, 785.500000000]: Registered joint 'front_steer_joint ' in the CommandJointInterface
[ INFO] [1690797187.756794570, 785.500000000]: Registered joint 'fr_steer_left_joint ' in the JointStateInterface
[ INFO] [1690797187.756822480, 785.500000000]: Registered joint 'fr_steer_left_joint ' in the CommandJointInterface
[ INFO] [1690797187.756853216, 785.500000000]: Registered joint 'fr_steer_right_joint ' in the JointStateInterface
[ INFO] [1690797187.756875032, 785.500000000]: Registered joint 'fr_steer_right_joint ' in the CommandJointInterface
[ INFO] [1690797187.756884551, 785.500000000]: Registered joint 'rear_wheel_joint ' in the JointStateInterface
[ INFO] [1690797187.756889537, 785.500000000]: Registered joint 'rear_wheel_joint ' in the CommandJointInterface
[ INFO] [1690797187.756898363, 785.500000000]: Registered joint 're_left_joint ' in the JointStateInterface
[ INFO] [1690797187.756902885, 785.500000000]: Registered joint 're_left_joint ' in the CommandJointInterface
[ INFO] [1690797187.756906903, 785.500000000]: Registered joint 're_right_joint ' in the JointStateInterface
[ INFO] [1690797187.756911093, 785.500000000]: Registered joint 're_right_joint ' in the CommandJointInterface
[ INFO] [1690797187.756919351, 785.500000000]: Registered joint 'fr_left_joint ' in the JointStateInterface
[ INFO] [1690797187.756946793, 785.500000000]: Registered joint 'fr_right_joint ' in the JointStateInterface
[ INFO] [1690797187.757777926, 785.500000000]: wheel_separation_w = 0.46
[ INFO] [1690797187.757808527, 785.500000000]: wheel_separation_h = 0.55
[ INFO] [1690797187.758018612, 785.500000000]: enable_ackermann_link = true
[ WARN] [1690797187.758196186, 785.500000000]: Joint limits won't be enforced for joint 'fr_steer_left_joint'.
[ WARN] [1690797187.758225743, 785.500000000]: Joint limits won't be enforced for joint 'fr_steer_right_joint'.
[ INFO] [1690797187.758373785, 785.500000000]: Trying to set pid param of 're_left_joint ' at PID proc in init()
[ INFO] [1690797187.765971314, 785.500000000]: Succeeded to set pid param of 're_left_joint ' at PID proc in init()
[ INFO] [1690797187.766005880, 785.500000000]: Trying to set pid param of 're_right_joint ' at PID proc in init()
[ INFO] [1690797187.774740659, 785.500000000]: Succeeded to set pid param of 're_right_joint ' at PID proc in init()
[ INFO] [1690797187.776952461, 785.500000000]: Loaded gazebo_ros_control.
# loading ackermann_steering_controller
[INFO] [1690879797.393407, 0.005000]: Controller Spawner: Waiting for service controller_manager/switch_controller
[INFO] [1690879797.395228, 0.005000]: Controller Spawner: Waiting for service controller_manager/unload_controller
[INFO] [1690879797.397174, 0.005000]: Loading controller: joint_state_publisher
[INFO] [1690879797.401840, 0.005000]: Loading controller: ackermann_steering_controller
[ INFO] [1690879797.410051951, 0.005000000]: Controller state will be published at 50Hz.
[ INFO] [1690879797.411131751, 0.005000000]: Wheel separation height will be multiplied by 1.
[ INFO] [1690879797.411578277, 0.005000000]: Wheel radius will be multiplied by 1.
[ INFO] [1690879797.412140663, 0.005000000]: Steer pos will be multiplied by 1.
[ INFO] [1690879797.412415635, 0.005000000]: Velocity rolling window size of 10.
[ INFO] [1690879797.412826470, 0.005000000]: Velocity commands will be considered old if they are older than 0.5s.
[ INFO] [1690879797.413816115, 0.005000000]: Allow mutiple cmd_vel publishers is enabled
[ INFO] [1690879797.414535241, 0.005000000]: Base frame_id set to robot_1/base_footprint
[ INFO] [1690879797.415084720, 0.005000000]: Odometry frame_id set to robot_1/odom
[ INFO] [1690879797.415519161, 0.005000000]: Publishing to tf is disabled
[ INFO] [1690879797.424819183, 0.005000000]: Odometry params : wheel separation height 0.608, wheel radius 0.137
[ INFO] [1690879797.426341719, 0.005000000]: Adding the rear wheel with joint name: rear_wheel_joint
[ INFO] [1690879797.426523520, 0.005000000]: Adding the front steer with joint name: front_steer_joint
[ INFO] [1690879797.426561437, 0.005000000]: Adding the subscriber: cmd_vel
[ INFO] [1690879797.428532234, 0.005000000]: Finished controller initialization
[INFO] [1690879797.428793, 0.005000]: Controller Spawner: Loaded controllers: joint_state_publisher, ackermann_steering_controller
[ INFO] [1690879797.493535147, 0.010000000]: front_steer_jnt_pos_ '0 ' at writeSim()
[INFO] [1690879797.493692, 0.010000]: Started controllers: joint_state_publisher, ackermann_steering_controller
```
- **bug**
```bash
[ INFO] [1690797640.614975004, 0.005000000]: Registered joint 'robot_1/front_steer_joint ' in the JointStateInterface
[ INFO] [1690797640.615191651, 0.005000000]: Registered joint 'robot_1/front_steer_joint ' in the CommandJointInterface
[ INFO] [1690797640.615227991, 0.005000000]: Registered joint 'robot_1/rear_wheel_joint ' in the JointStateInterface
[ INFO] [1690797640.615255076, 0.005000000]: Registered joint 'robot_1/rear_wheel_joint ' in the CommandJointInterface
[ INFO] [1690797640.616111093, 0.005000000]: wheel_separation_w = 0.47
[ INFO] [1690797640.616140099, 0.005000000]: wheel_separation_h = 0.60986
[ INFO] [1690797640.616365023, 0.005000000]: enable_ackermann_link = true
Segmentation fault (core dumped)
[gazebo-2] process has died [pid 68696, exit code 139, cmd /opt/ros/melodic/lib/gazebo_ros/gzserver -e ode /home/user/catkin_ws/src/hunter_simulation/src/hunter2_explorer/world/city.world __name:=gazebo __log:=/home/user/.ros/log/15c5f0ae-2f89-11ee-bc70-00155d5eef85/gazebo-2.log].
log file: /home/user/.ros/log/15c5f0ae-2f89-11ee-bc70-00155d5eef85/gazebo-2*.log
```
### 8. Local planner
#### 8.1 DWA_local_planner
**Problem:** DWA assumes that the robot can move only in the direction of its heading, which means it assumes the robot has non-holonomic constraints. This makes it less suitable for robots with complex or holonomic movement abilities. 在测试过程中发现当目标点设置在机器人后方时，DWA难以生成局部路径。
#### 8.2 TEB_local_planner

<img src="images/teb_local_planner.gif" width="80%">

- **Compile**
  ```bash
  # install dependencies
  sudo apt install ros-${ROS_DISTRO}-teb-local-planner
  # clone the source code
  cd ~/catkin_ws/src
  git clone https://github.com/rst-tu-dortmund/teb_local_planner.git
  # switch branch
  git checkout melodic-devel
  # compile
  cd ~/catkin_ws && catkin_make
  ```
- **Important parameters**
  [调参指南](https://www.guyuehome.com/37996)
  1. **odom_topic:** odom # odom话题，用于获取机器人的位姿信息，`ackermann_steering_controller`的odom_topic为`robot_1/ackermann_steering_controller/odom`, 建图节点的odom_topic为`robot_1/Odometry`
  2. **map_frame:** 用于全局规划的frame，统一设置为`robot_1/map`
- **Bug**
  1. 在rviz里发布`nav_goal`没有反应：需要给`move_base_simple/goal`加上namespace
  ```xml
  <remap from="move_base_simple/goal" to="robot_1/move_base_simple/goal"/>
  ```
