import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan
from nav_msgs.msg import Odometry
import math
import numpy as np
import time
import subprocess

class EnvWrapper(Node):
    def __init__(self):
        super().__init__('dqn_environment')

        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.scan_sub = self.create_subscription(LaserScan, '/scan', self.scan_callback, 10)
        self.odom_sub = self.create_subscription(Odometry, '/odom', self.odom_callback, 10)

        self.lidar_data = None
        self.position = None
        self.yaw = 0.0

        self.goal_x = 2.0
        self.goal_y = 0.0
        self.prev_dist = 0.0 

        # --- MODO SEGURO (Velocidad 0.25) ---
        # Bajamos de 0.35 a 0.25 para evitar que se vuelque al chocar o girar
        self.actions = [
            (0.25, 0.0),   # 0: Adelante (Seguro)
            (0.15, 0.5),   # 1: Giro suave izq
            (0.15, -0.5),  # 2: Giro suave der
            (0.0, 1.2),    # 3: Giro FUERTE izq
            (0.0, -1.2),   # 4: Giro FUERTE der
            (0.20, 0.4),   # 5: Curva Rápida Izq
            (0.20, -0.4)   # 6: Curva Rápida Der
        ]

    # ----------------------- CALLBACKS -----------------------
    def scan_callback(self, msg):
        self.lidar_data = msg.ranges

    def odom_callback(self, msg):
        self.position = msg.pose.pose.position
        q = msg.pose.pose.orientation
        siny_cosp = 2 * (q.w * q.z + q.x * q.y)
        cosy_cosp = 1 - 2 * (q.y * q.y + q.z * q.z)
        self.yaw = math.atan2(siny_cosp, cosy_cosp)

    # ----------------------- ESTADO -----------------------
    def get_state_params(self):
        if self.position is None:
            return 0.0, 0.0
        dx = self.goal_x - self.position.x
        dy = self.goal_y - self.position.y
        distance = math.sqrt(dx**2 + dy**2)
        angle_to_goal = math.atan2(dy, dx)
        heading = angle_to_goal - self.yaw

        while heading > math.pi: heading -= 2 * math.pi
        while heading < -math.pi: heading += 2 * math.pi

        return distance, heading

    # ----------------------- RESET -----------------------
    def reset_gazebo_robot(self):
        # Levantamos Z a 0.25 (más alto) para desenredarlo si se cae
        cmd = [
            'ros2', 'service', 'call',
            '/gazebo/set_entity_state',
            'gazebo_msgs/srv/SetEntityState',
            '{state: {name: "turtlebot3_waffle", pose: {position: {x: 0.0, y: 0.0, z: 0.25}, orientation: {w: 1.0}}}}'
        ]
        subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        twist = Twist()
        for _ in range(4): 
            self.cmd_vel_pub.publish(twist)
            rclpy.spin_once(self, timeout_sec=0.01)
            time.sleep(0.01)

    def reset(self):
        self.reset_gazebo_robot()

        while True:
            gx = np.random.uniform(-1.8, 1.8)
            gy = np.random.uniform(-1.8, 1.8)
            if math.sqrt(gx**2 + gy**2) > 0.8:
                self.goal_x = gx
                self.goal_y = gy
                break

        self.lidar_data = None
        start_time = time.time()
        while self.lidar_data is None and (time.time() - start_time < 3.0):
            rclpy.spin_once(self, timeout_sec=0.01)

        if self.lidar_data is None: self.lidar_data = [3.5] * 360

        dist, angle = self.get_state_params()
        self.prev_dist = dist
        return self.lidar_data, dist, angle

    # ----------------------- STEP -----------------------
    def step(self, action_idx):
        linear, angular = self.actions[action_idx]

        twist = Twist()
        twist.linear.x = float(linear)
        twist.angular.z = float(angular)
        self.cmd_vel_pub.publish(twist)

        # Espera reducida
        for _ in range(2):
            rclpy.spin_once(self, timeout_sec=0.02)
            time.sleep(0.02)

        raw_lidar = self.lidar_data if self.lidar_data is not None else [3.5] * 360
        
        # --- PARCHE ANTI-TRANQUE ---
        clean_lidar = []
        for x in raw_lidar:
            if math.isinf(x) or math.isnan(x):
                clean_lidar.append(3.5)
            elif x < 0.13: # Filtro nariz robot
                clean_lidar.append(3.5)
            else:
                clean_lidar.append(x)
        
        if len(clean_lidar) > 0:
            min_laser = min(clean_lidar)
        else:
            min_laser = 3.5

        dist, angle = self.get_state_params()

        # Recompensas
        reward = 0.0
        done = False
        success = False
        
        diff_dist = self.prev_dist - dist
        reward += (diff_dist * 50.0) 
        self.prev_dist = dist

        if min_laser < 0.40:
            reward -= 2.0 

        reward -= 0.1 

        if action_idx in [3, 4]:
            reward -= 0.2

        # Colisión
        if min_laser < 0.12: 
            reward = -150.0 
            done = True
            print(f"--- CHOQUE REAL (Dist: {min_laser:.2f}) ---")

        elif dist < 0.25:
            reward = 300.0
            done = True
            success = True
            print("*** ¡META ALCANZADA! ***")

        return clean_lidar, dist, angle, reward, done, success
