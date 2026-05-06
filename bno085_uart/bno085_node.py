#!/usr/bin/env python3
import math
import struct
import serial
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu
from geometry_msgs.msg import Vector3Stamped

PACKET_SIZE = 19
HEADER = b'\xAA\xAA'
BAUD_RATE = 115200
MG_TO_MS2 = 9.80665 / 1000.0   # 1 mg → m/s²
DEG_TO_RAD = math.pi / 180.0


def euler_to_quaternion(yaw_rad: float, pitch_rad: float, roll_rad: float):
    cy, sy = math.cos(yaw_rad * 0.5), math.sin(yaw_rad * 0.5)
    cp, sp = math.cos(pitch_rad * 0.5), math.sin(pitch_rad * 0.5)
    cr, sr = math.cos(roll_rad * 0.5), math.sin(roll_rad * 0.5)
    return (
        sr * cp * cy - cr * sp * sy,   # x
        cr * sp * cy + sr * cp * sy,   # y
        cr * cp * sy - sr * sp * cy,   # z
        cr * cp * cy + sr * sp * sy,   # w
    )


class BNO085Node(Node):
    def __init__(self):
        super().__init__('bno085_node')

        self.declare_parameter('port', '/dev/ttyUSB0')
        self.declare_parameter('frame_id', 'imu_link')

        port = self.get_parameter('port').get_parameter_value().string_value
        self.frame_id = self.get_parameter('frame_id').get_parameter_value().string_value

        self.imu_pub = self.create_publisher(Imu, 'imu/data', 10)
        self.euler_pub = self.create_publisher(Vector3Stamped, 'imu/euler', 10)

        try:
            self.ser = serial.Serial(port, BAUD_RATE, timeout=1.0)
            self.get_logger().info(f'Port açıldı: {port}')
        except serial.SerialException as e:
            self.get_logger().fatal(f'Seri port açılamadı: {e}')
            raise

        self._buf = bytearray()
        self.create_timer(0.001, self._read_serial)

    def _read_serial(self):
        waiting = self.ser.in_waiting
        if waiting == 0:
            return

        self._buf.extend(self.ser.read(waiting))

        while len(self._buf) >= PACKET_SIZE:
            idx = self._buf.find(HEADER)
            if idx == -1:
                self._buf.clear()
                return
            if idx > 0:
                del self._buf[:idx]
            if len(self._buf) < PACKET_SIZE:
                return

            packet = self._buf[:PACKET_SIZE]
            if (sum(packet[2:18]) & 0xFF) != packet[18]:
                del self._buf[:2]   # bozuk paket, bir adım ileri
                continue

            self._publish(packet)
            del self._buf[:PACKET_SIZE]

    def _publish(self, pkt: bytes):
        yaw_raw, pitch_raw, roll_raw = struct.unpack_from('<hhh', pkt, 3)
        ax_raw, ay_raw, az_raw = struct.unpack_from('<hhh', pkt, 9)

        yaw_r = yaw_raw * 0.01 * DEG_TO_RAD
        pitch_r = pitch_raw * 0.01 * DEG_TO_RAD
        roll_r = roll_raw * 0.01 * DEG_TO_RAD

        qx, qy, qz, qw = euler_to_quaternion(yaw_r, pitch_r, roll_r)

        now = self.get_clock().now().to_msg()

        imu = Imu()
        imu.header.stamp = now
        imu.header.frame_id = self.frame_id
        imu.orientation.x = qx
        imu.orientation.y = qy
        imu.orientation.z = qz
        imu.orientation.w = qw
        imu.orientation_covariance[0] = -1.0        # bilinmiyor
        imu.angular_velocity_covariance[0] = -1.0   # RVC'de yok
        imu.linear_acceleration.x = ax_raw * MG_TO_MS2
        imu.linear_acceleration.y = ay_raw * MG_TO_MS2
        imu.linear_acceleration.z = az_raw * MG_TO_MS2
        imu.linear_acceleration_covariance[0] = -1.0
        self.imu_pub.publish(imu)

        euler = Vector3Stamped()
        euler.header.stamp = now
        euler.header.frame_id = self.frame_id
        euler.vector.x = roll_raw * 0.01    # derece
        euler.vector.y = pitch_raw * 0.01
        euler.vector.z = yaw_raw * 0.01
        self.euler_pub.publish(euler)

    def destroy_node(self):
        if hasattr(self, 'ser') and self.ser.is_open:
            self.ser.close()
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = BNO085Node()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
