import math
import time

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
from std_srvs.srv import Empty


def aci_normalize(aci):
    """Aciyi -pi ile +pi arasina getirir."""
    return math.atan2(math.sin(aci), math.cos(aci))


class Yildiz(Node):
    def __init__(self):
        super().__init__('yildiz_cizici')

        # Parametre: kenar uzunlugu (varsayilan 4.0)
        self.declare_parameter('kenar', 4.0)

        self.pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.sub = self.create_subscription(
            Pose, '/turtle1/pose', self.pose_callback, 10)
        self.clear_client = self.create_client(Empty, '/clear')

        self.x = self.y = self.yaw = 0.0
        self.pose_geldi = False

    def pose_callback(self, msg):
        self.x = msg.x
        self.y = msg.y
        self.yaw = msg.theta
        self.pose_geldi = True

    def bekle(self, sure=0.1):
        bitis = time.monotonic() + sure
        while True:
            kalan = bitis - time.monotonic()
            if kalan <= 0:
                break
            rclpy.spin_once(self, timeout_sec=kalan)

    def dur(self):
        self.pub.publish(Twist())

    def move(self, speed, distance):
        """Pose'a bakarak 'distance' kadar ileri gider, sona yaklastikca yavaslar."""
        msg = Twist()
        x0, y0 = self.x, self.y
        while True:
            gidilen = math.hypot(self.x - x0, self.y - y0)
            kalan = distance - gidilen
            if kalan <= 0.005:
                break
            msg.linear.x = min(speed, 3.0 * kalan + 0.05)
            self.pub.publish(msg)
            self.bekle(0.02)
        self.dur()

    def rotate(self, derece):
        """Pose'a bakarak 'derece' kadar doner (+ sola, - saga)."""
        hedef = aci_normalize(self.yaw + math.radians(derece))
        self.set_yaw(hedef)

    def set_yaw(self, hedef):
        """Kaplumbagayi verilen mutlak yone (radyan) cevirir."""
        msg = Twist()
        while True:
            hata = aci_normalize(hedef - self.yaw)
            if abs(hata) < 0.002:
                break
            msg.angular.z = 4.0 * hata
            self.pub.publish(msg)
            self.bekle(0.02)
        self.dur()

    def set_desired_orientation(self, hedef_derece):
        self.set_yaw(math.radians(hedef_derece))

    def go_to_goal(self, x_goal, y_goal):
        msg = Twist()
        while True:
            mesafe = math.hypot(x_goal - self.x, y_goal - self.y)
            if mesafe < 0.01:
                break
            istenen = math.atan2(y_goal - self.y, x_goal - self.x)
            hata = aci_normalize(istenen - self.yaw)
            msg.linear.x = min(2.0, 1.5 * mesafe)
            msg.angular.z = 6.0 * hata
            self.pub.publish(msg)
            self.bekle(0.02)
        self.dur()

    def ekrani_temizle(self):
        """Bonus: /clear servisini cagirip ekrandaki cizgileri siler."""
        if not self.clear_client.wait_for_service(timeout_sec=5.0):
            self.get_logger().warn('/clear servisi bulunamadi, atlaniyor')
            return
        future = self.clear_client.call_async(Empty.Request())
        rclpy.spin_until_future_complete(self, future)
        self.get_logger().info('Ekran temizlendi (/clear)')

    def yildiz(self, kenar):
        for i in range(5):
            self.move(2.0, kenar)
            self.rotate(144)
            self.get_logger().info(f'Kenar {i + 1}/5 tamam')


def main(args=None):
    rclpy.init(args=args)
    node = Yildiz()

    # Ilk pose mesaji gelene kadar bekle
    while not node.pose_geldi:
        node.bekle(0.1)

    kenar = node.get_parameter('kenar').value
    node.get_logger().info(f'Kenar uzunlugu: {kenar}')

    # 1) Baslangic noktasina git ve yonu 0 derece yap
    node.go_to_goal(3.0, 3.0)
    node.set_desired_orientation(0)

    # 2) Bonus: cizime baslamadan once ekrani temizle
    node.ekrani_temizle()

    # 3) Yildizi ciz
    node.yildiz(kenar)
    node.get_logger().info('Yildiz tamamlandi!')

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
