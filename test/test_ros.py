# SPDX-FileCopyrightText: 2026 Shuji Togawa
# SPDX-License-Identifier: BSD-3-Clause

from time import monotonic
from uuid import uuid4

import pytest

rclpy = pytest.importorskip("rclpy")
from nav_msgs.msg import Odometry
from rclpy.executors import SingleThreadedExecutor
from std_msgs.msg import Float64
from std_srvs.srv import Trigger

from trip_meter.node import TripMeterNode


def spin_until(executor, condition):
    deadline = monotonic() + 10.0
    while not condition():
        assert monotonic() < deadline, "Timed out waiting for ROS 2 communication"
        executor.spin_once(timeout_sec=0.05)


def test_topics_and_services():
    namespace = "/trip_meter_test_" + uuid4().hex
    rclpy.init(args=["--ros-args", "-r", f"__ns:={namespace}"])
    executor = SingleThreadedExecutor()
    meter = None
    driver = None
    try:
        meter = TripMeterNode()
        driver = rclpy.create_node("trip_meter_test_driver")
        executor.add_node(meter)
        executor.add_node(driver)
        publisher = driver.create_publisher(Odometry, "odom", 10)
        distances = []
        subscription = driver.create_subscription(
            Float64, "trip_distance", lambda msg: distances.append(msg.data), 10,
        )
        finish_lap = driver.create_client(Trigger, "finish_lap")
        reset_trip = driver.create_client(Trigger, "reset_trip")
        spin_until(executor, lambda: publisher.get_subscription_count() > 0
                   and subscription.get_publisher_count() > 0
                   and finish_lap.service_is_ready() and reset_trip.service_is_ready())

        for index, (position, expected) in enumerate([(0.0, 0.0), (1.5, 1.5), (50.0, 1.5)]):
            message = Odometry()
            message.header.frame_id = "odom"
            message.pose.pose.position.x = position
            publisher.publish(message)
            spin_until(executor, lambda: len(distances) > index)
            assert distances[-1] == expected

        lap = finish_lap.call_async(Trigger.Request())
        spin_until(executor, lap.done)
        assert lap.result().success
        assert lap.result().message == "lap=1 distance_m=1.500 rejected_steps=1"

        reset = reset_trip.call_async(Trigger.Request())
        spin_until(executor, lambda: reset.done() and distances[-1] == 0.0)
        assert reset.result().success
    finally:
        executor.shutdown()
        if driver is not None:
            driver.destroy_node()
        if meter is not None:
            meter.destroy_node()
        rclpy.try_shutdown()
