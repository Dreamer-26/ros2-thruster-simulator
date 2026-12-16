from setuptools import setup

package_name = "motor_sim"

setup(
    name=package_name,
    version="0.1.0",
    packages=[package_name],
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml", "README.md"]),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="Shivayogi Urolagin",
    maintainer_email="shivayogiurolagin96@gmail.com",
    description=(
        "ROS 2 dual-thruster motor control simulator with "
        "velocity-to-RPM conversion, simulated motor response "
        "and real-time RPM telemetry."
    ),
    license="All rights reserved",
    entry_points={
        "console_scripts": [
            "controller = motor_sim.controller:main",
        ],
    },
)
