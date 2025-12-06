import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import Twist


class GestureCmdVelNode(Node):
    def __init__(self):
        super().__init__('gesture_cmd_vel_node')

        # Suscriptor al gesto detectado
        self.subscription = self.create_subscription(
            String,
            '/gesture_command',
            self.gesture_callback,
            10
        )

        # Publicador a cmd_vel
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)

        # Velocidades configurables
        self.linear_speed = 0.15   # m/s
        self.angular_speed = 0.7   # rad/s

        self.get_logger().info('Nodo GestureCmdVelNode iniciado. Esperando gestos...')

    def gesture_callback(self, msg: String):
        gesture = msg.data.strip()
        cmd = Twist()

        if gesture == 'forward':
            cmd.linear.x = self.linear_speed
            cmd.angular.z = 0.0

        elif gesture == 'backward':
            cmd.linear.x = -self.linear_speed
            cmd.angular.z = 0.0

        elif gesture == 'left':
            cmd.linear.x = 0.0
            cmd.angular.z = self.angular_speed

        elif gesture == 'right':
            cmd.linear.x = 0.0
            cmd.angular.z = -self.angular_speed

        elif gesture == 'stop' or gesture == 'none':
            cmd.linear.x = 0.0
            cmd.angular.z = 0.0

        else:
            cmd.linear.x = 0.0
            cmd.angular.z = 0.0

        # Publicar comando
        self.cmd_pub.publish(cmd)

        self.get_logger().info(
            f'Gesto: {gesture} -> cmd_vel: lin={cmd.linear.x:.2f}, ang={cmd.angular.z:.2f}'
        )


def main(args=None):
    rclpy.init(args=args)
    node = GestureCmdVelNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
