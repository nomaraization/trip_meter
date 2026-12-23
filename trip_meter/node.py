# SPDX-FileCopyrightText: 2026 Shuji Togawa
# SPDX-License-Identifier: BSD-3-Clause

import rclpy
from nav_msgs.msg import Odometry
from rcl_interfaces.msg import ParameterDescriptor
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from std_msgs.msg import Float64
from std_srvs.srv import Trigger

from .meter import TripMeter


class TripMeterNode(Node):
    def __init__(self):
        super().__init__("trip_meter")
        limit = self.declare_parameter(
            "max_step_m", 2.0,
            ParameterDescriptor(read_only=True, description="Maximum accepted odometry step in meters"),
        ).value
        self.meter = TripMeter(limit)
        self.distance = self.create_publisher(Float64, "trip_distance", 10)
        self.create_subscription(Odometry, "odom", self.on_odometry, qos_profile_sensor_data)
        self.create_service(Trigger, "finish_lap", self.on_finish_lap)
        self.create_service(Trigger, "reset_trip", self.on_reset)

    def on_odometry(self, message):
        point = message.pose.pose.position
        self.meter.update(point.x, point.y, message.header.frame_id)
        self.distance.publish(Float64(data=self.meter.total_m))

    def on_finish_lap(self, request, response):
        number, distance, rejected = self.meter.finish_lap()
        response.success = True
        response.message = f"lap={number} distance_m={distance:.3f} rejected_steps={rejected}"
        return response

    def on_reset(self, request, response):
        self.meter.reset()
        self.distance.publish(Float64(data=0.0))
        response.success = True
        response.message = "Trip reset"
        return response


def main(args=None):
    rclpy.init(args=args)
    node = None
    try:
        node = TripMeterNode()
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        if node is not None:
            node.destroy_node()
        rclpy.try_shutdown()
