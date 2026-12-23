# SPDX-FileCopyrightText: 2026 Shuji Togawa
# SPDX-License-Identifier: BSD-3-Clause
from setuptools import setup

setup(
    name="trip_meter",
    version="0.1.0",
    packages=["trip_meter"],
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/trip_meter"]),
        ("share/trip_meter", ["package.xml", "LICENSE"]),
    ],
    install_requires=["setuptools"],
    maintainer="Shuji Togawa",
    maintainer_email="342796872+nomaraization@users.noreply.github.com",
    description="Measure planar travel distance and compare laps from odometry.",
    license="BSD-3-Clause",
    entry_points={"console_scripts": ["trip_meter = trip_meter.node:main"]},
)
