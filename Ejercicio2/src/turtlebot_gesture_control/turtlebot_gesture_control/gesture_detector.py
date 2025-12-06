import cv2
import mediapipe as mp
import numpy as np

import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class GestureNode(Node):
    def __init__(self):
        super().__init__('gesture_node')

        self.publisher_ = self.create_publisher(String, '/gesture_command', 10)

        # Abrir camera
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            self.get_logger().error("Error: no se puede abrir la cámara.")

        # Pose detection
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose()

        # Timer del nodo (20 Hz)
        self.timer = self.create_timer(0.05, self.timer_callback)

    def compute_angle(self, a, b, c):
        a, b, c = np.array(a), np.array(b), np.array(c)
        ba = a - b
        bc = c - b
        cosang = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc) + 1e-6)
        cosang = np.clip(cosang, -1.0, 1.0)
        return np.degrees(np.arccos(cosang))

    def classify_gesture(self, lm):
        # Coordenadas de hombro, codo y muñeca del brazo derecho
        shoulder = lm[12]
        elbow = lm[14]
        wrist = lm[16]

        shoulder_xy = [shoulder.x, shoulder.y]
        elb
import cv2
import mediapipe as mp
import numpy as np

import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class GestureNode(Node):
    def __init__(self):
        super().__init__('gesture_node')

        self.publisher_ = self.create_publisher(String, '/gesture_command', 10)

        # Abrir camera
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            self.get_logger().error("Error: no se puede abrir la cámara.")

        # Pose detection
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose()

        # Timer del nodo (20 Hz)
        self.timer = self.create_timer(0.05, self.timer_callback)

    def compute_angle(self, a, b, c):
        a, b, c = np.array(a), np.array(b), np.array(c)
        ba = a - b
        bc = c - b
        cosang = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc) + 1e-6)
        cosang = np.clip(cosang, -1.0, 1.0)
        return np.degrees(np.arccos(cosang))

    def classify_gesture(self, lm):
        # Coordenadas de hombro, codo y muñeca del brazo derecho
        shoulder = lm[12]
        elbow = lm[14]
        wrist = lm[16]

        shoulder_xy = [shoulder.x, shoulder.y]
        elbow_xy = [elbow.x, elbow.y]
        wrist_xy = [wrist.x, wrist.y]

        angle_elbow = self.compute_angle(shoulder_xy, elbow_xy, wrist_xy)

        gesture = "none"

        # Clasificación básica de ángulos
        if angle_elbow < 40:
            gesture = "forward"
        elif angle_elbow > 150:
            gesture = "backward"
        elif 60 < angle_elbow < 110:
            gesture = "stop"

        # Izquierda / derecha por posición horizontal de la mano
        if wrist.x < shoulder.x - 0.1:
            gesture = "left"
        elif wrist.x > shoulder.x + 0.1:
            gesture = "right"

        return gesture, angle_elbow

    def timer_callback(self):
        ret, frame = self.cap.read()
        if not ret:
            return

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.pose.process(rgb)

        if results.pose_landmarks:
            lm = results.pose_landmarks.landmark
            gesture, angle = self.classify_gesture(lm)

            msg = String()
            msg.data = gesture
            self.publisher_.publish(msg)

            # Mostrar en ventana
            cv2.putText(frame, f"Gesto: {gesture}", (10, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(frame, f"Angulo: {angle:.1f}", (10, 80),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)

        cv2.imshow("Gesture Control", frame)

        if cv2.waitKey(1) & 0xFF == 27:  # Tecla ESC
            rclpy.shutdown()

def main(args=None):
    rclpy.init(args=args)
    node = GestureNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.cap.release()
        cv2.destroyAllWindows()
        node.destroy_node()
        rclpy.shutdown()
