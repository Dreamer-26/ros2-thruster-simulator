# ROS 2 Dual Thruster Motor Simulator

![ROS 2](https://img.shields.io/badge/ROS_2-Humble-22314E)
![Python](https://img.shields.io/badge/Python-3.10-3776AB)
![Ubuntu](https://img.shields.io/badge/Ubuntu-22.04-E95420)
![Unit Tests](https://img.shields.io/badge/Unit_Tests-10%2F10_Passed-success)
![Integration Tests](https://img.shields.io/badge/Integration_Checks-5%2F5_Passed-success)
[▶ Project Demonstration](https://dreamer-26.github.io/ros2-thruster-simulator/)
&nbsp; | &nbsp;
[Simulation Results](#12-simulation-results-and-visualization)
&nbsp; | &nbsp;
[System Architecture](#3-system-architecture)
&nbsp; | &nbsp;
[Installation](#9-installation-and-execution)

---
A ROS 2 based motor control firmware simulator developed for
underwater robotics applications. The system receives velocity
commands, calculates individual thruster RPM, simulates motor
response and publishes real-time telemetry through ROS 2 topics.

## 1. Project overview

The simulator represents two independently controlled horizontal
thrusters using a simplified differential thrust model.

The system accepts linear and angular velocity commands through
the `/cmd_vel` topic and converts them into individual motor
speed targets.

A rate-limited motor model simulates gradual acceleration and
deceleration, while a command timeout mechanism automatically
brings the motors to rest when communication is interrupted.

The complete system operates without physical motor hardware.

## 2. Key features

- ROS 2 publisher and subscriber communication
- Velocity-to-RPM conversion
- Independent left and right thruster control
- Gradual acceleration and deceleration
- Bidirectional motor operation
- Configurable maximum RPM
- Automatic command timeout
- Real-time RPM telemetry at a nominal 20 Hz
- Keyboard teleoperation support
- Live graphical visualization using rqt_plot
- Automated unit and integration testing

## 3. System architecture

```mermaid
flowchart TD
    A["Keyboard Teleoperation / Test Commands"]
    B["/cmd_vel — Twist"]
    C["Motor Controller Node"]
    D["Velocity to RPM Conversion"]
    E["RPM Limiter"]
    F["Motor Response Simulation"]
    G["Command Timeout Monitor"]
    H["/left_rpm"]
    I["/right_rpm"]
    J["Real-Time Telemetry Visualization"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    G --> F
    F --> H
    F --> I
    H --> J
    I --> J

    style A fill:#DCEBFF,stroke:#2563EB,color:#111827
    style C fill:#DBEAFE,stroke:#2563EB,color:#111827
    style F fill:#CCFBF1,stroke:#0D9488,color:#111827
    style G fill:#FEF3C7,stroke:#D97706,color:#111827
    style J fill:#DCFCE7,stroke:#16A34A,color:#111827
```

## 4. Development environment

| Component | Specification |
|---|---|
| Operating system | Ubuntu 22.04 LTS |
| ROS distribution | ROS 2 Humble |
| Programming language | Python 3.10 |
| ROS client library | rclpy |
| Build system | ament_python |
| Build tool | colcon |
| Visualization | rqt_plot |
| Teleoperation | teleop_twist_keyboard |

## 5. Mathematical model

### 5.1 Velocity-to-RPM conversion

The simulator uses a simplified differential thrust allocation
model to calculate the individual motor RPM targets.

**Left thruster**

$$
RPM_L = K_v v - K_\omega \omega
$$

**Right thruster**

$$
RPM_R = K_v v + K_\omega \omega
$$

| Parameter | Description | Value |
|---|---|---|
| v | Linear velocity | m/s |
| ω | Angular velocity | rad/s |
| Kv | Linear velocity gain | 1000 RPM per m/s |
| Kω | Angular velocity gain | 500 RPM per rad/s |

The conversion gains are assumed simulation parameters.

Positive RPM represents forward thrust, while negative RPM
represents reverse thrust.

### 5.2 Example calculation

For a linear velocity of 0.5 m/s and an angular velocity
of 0.4 rad/s:

$$
RPM_L = 1000(0.5)-500(0.4)=300
$$

$$
RPM_R = 1000(0.5)+500(0.4)=700
$$

The difference in thruster speeds represents a left-turn command.

### 5.3 Motor response simulation

Motor response is simulated using a rate-limited model.

The maximum permissible RPM change during each update is:

$$
\Delta RPM_{max} = R \times \Delta t
$$

Where:

- R = Maximum RPM change per second
- Δt = Elapsed time between updates

With a ramp rate of 1000 RPM/s and a nominal update interval
of 0.05 seconds, the motor speed changes by up to 50 RPM
per update.

The motor progressively approaches the target RPM without
overshooting it.

### 5.4 RPM limiting and command timeout

Each motor target is independently limited between
-1000 RPM and +1000 RPM.

If no velocity command is received for one second, both
target RPM values are set to zero. The motors then
decelerate gradually until stationary.

## 6. ROS 2 communication

**Node name:** `/motor_controller`

| Topic | Message type | Direction |
|---|---|---|
| `/cmd_vel` | geometry_msgs/msg/Twist | Subscriber |
| `/left_rpm` | std_msgs/msg/Float64 | Publisher |
| `/right_rpm` | std_msgs/msg/Float64 | Publisher |

The controller uses `linear.x` for forward velocity and
`angular.z` for yaw rate.

## 7. Configurable parameters

| Parameter | Default value | Description |
|---|---:|---|
| max_rpm | 1000.0 | Maximum motor RPM |
| ramp_rate | 1000.0 | Maximum RPM change per second |
| timeout | 1.0 | Command timeout in seconds |

These parameters can be configured during node startup
without modifying the source code.

```bash
ros2 run motor_sim controller --ros-args \
  -p max_rpm:=800.0 \
  -p ramp_rate:=600.0 \
  -p timeout:=1.5
```

## 8. Repository structure

```text
motor_sim/
├── docs/
│   ├── images/
│   │   ├── motor_rpm_telemetry.png
│   │   ├── command_timeout1.png
│   │   ├── command_timeout2.png
│   │   ├── ros2_node_graph.png
│   │   └── integration_tests.png
│   └── videos/
│       └── ROS2_Dual_Thruster.mp4
├── motor_sim/
│   ├── __init__.py
│   ├── controller.py
│   └── model.py
├── resource/
│   └── motor_sim
├── test/
│   ├── test_model.py
│   └── live_check.py
├── .gitignore
├── package.xml
├── setup.cfg
├── setup.py
└── README.md
```

| File | Responsibility |
|---|---|
| model.py | Motor calculations and response simulation |
| controller.py | ROS 2 communication and telemetry |
| test_model.py | Automated motor model unit tests |
| live_check.py | Live ROS 2 integration checks |
| package.xml | Package dependencies |
| setup.py | Package installation and executable registration |

## 9. Installation and execution

### 9.1 Prerequisites

Install ROS 2 Humble and the required development tools.

Optional visualization and teleoperation packages:

```bash
sudo apt install ros-humble-rqt-plot \
ros-humble-teleop-twist-keyboard
```

### 9.2 Create a workspace

```bash
mkdir -p ~/thruster_ws/src
cd ~/thruster_ws/src
```

Clone this repository into the workspace as `motor_sim`.

```bash
git clone https://github.com/Dreamer-26/ros2-thruster-simulator.git motor_sim
```

### 9.3 Build the package

```bash
source /opt/ros/humble/setup.bash
cd ~/thruster_ws
colcon build --symlink-install --packages-select motor_sim
source install/setup.bash
```

### 9.4 Configure each terminal

Run the following commands in every new terminal used
for the simulation.

```bash
source /opt/ros/humble/setup.bash
source ~/thruster_ws/install/setup.bash
export ROS_DOMAIN_ID=37
```

Use a dedicated ROS domain for simulation.

### 9.5 Start the motor controller

**Terminal 1**

```bash
ros2 run motor_sim controller
```

### 9.6 Start keyboard teleoperation

**Terminal 2**

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

### 9.7 Start real-time visualization

**Terminal 3**

```bash
ros2 run rqt_plot rqt_plot /left_rpm/data /right_rpm/data
```

## 10. Keyboard controls

| Key | Operation |
|---|---|
| `i` | Forward |
| `,` | Reverse |
| `u` | Forward left |
| `o` | Forward right |
| `j` | Rotate left |
| `l` | Rotate right |
| `k` | Stop |
| `q` | Increase speed |
| `z` | Decrease speed |

Hold the movement keys to maintain repeated velocity commands.

## 11. Testing and validation

### 11.1 Unit testing

The motor model can be tested independently of ROS 2.

```bash
cd ~/thruster_ws/src/motor_sim
python3 -B -m unittest discover -s test -v
```

| Test case | Result |
|---|---|
| Idle state | Passed |
| Forward acceleration | Passed |
| Left turn | Passed |
| Right turn | Passed |
| Reverse operation | Passed |
| RPM limiting | Passed |
| Command timeout | Passed |
| Command refresh | Passed |
| Controlled stopping | Passed |
| Invalid input handling | Passed |

**Result: 10/10 unit tests passed.**

### 11.2 Live ROS 2 integration testing

Start the motor controller with default parameters and
ensure no other velocity command publisher is running.

Execute the following in a second configured terminal.

```bash
cd ~/thruster_ws/src/motor_sim
python3 -B test/live_check.py
```

The following results were obtained during live testing
on Ubuntu 22.04 with ROS 2 Humble.

| Test case | Expected RPM (L, R) | Observed RPM (L, R) | Result |
|---|---|---|---|
| Forward | 500, 500 | 500, 500 | Passed |
| Left turn | 300, 700 | 300, 700 | Passed |
| Reverse | -500, -500 | -500, -500 | Passed |
| RPM limiter | 1000, 1000 | 1000, 1000 | Passed |
| Command timeout | 0, 0 | 0, 0 | Passed |

**Result: 5/5 live integration checks passed.**

### 11.3 Manual telemetry monitoring

```bash
ros2 topic echo /left_rpm
```

```bash
ros2 topic echo /right_rpm
```

The publication frequency can be monitored using:

```bash
ros2 topic hz /left_rpm
```

## 12. Simulation results and visualization

### 12.1 Dual thruster RPM telemetry

The following graph demonstrates the motor response under
forward motion, differential turning, reverse operation,
RPM limiting and controlled deceleration.

![Dual Thruster RPM Telemetry](docs/images/motor_rpm_telemetry.png)

*Figure 1. Real-time motor RPM response under multiple velocity commands.*

### 12.2 Command timeout and automatic stopping

A command timeout mechanism automatically initiates motor
deceleration when no velocity commands are received for
one second.

#### Overall response

![Overall Command Timeout](docs/images/command_timeout1.png)

*Figure 2. Overall motor response following communication interruption.*

#### Detailed response

![Detailed Command Timeout](docs/images/command_timeout2.png)

*Figure 3. Detailed acceleration, steady-state operation and automatic
deceleration of both thrusters.*

The left and right thrusters reach 300 RPM and 700 RPM
respectively. Following the timeout, both motors gradually
decelerate to zero RPM.

### 12.3 ROS 2 communication architecture

The ROS 2 computation graph illustrates communication between
the keyboard teleoperation node, motor controller and
real-time telemetry visualization node.

![ROS 2 Node Graph](docs/images/ros2_node_graph.png)

*Figure 4. Live ROS 2 node and topic communication architecture.*

### 12.4 Automated testing results

The simulator was validated using independent unit tests
and live ROS 2 integration checks.

![Testing Results](docs/images/integration_tests.png)

*Figure 5. Successful execution of 10 unit tests and 5 live integration checks.*

## 13. Project demonstration

The screen recording demonstrates the working implementation
of the ROS 2 dual-thruster motor simulator.

- Motor controller initialization
- Keyboard-based teleoperation
- Real-time RPM telemetry
- Differential thruster operation
- ROS 2 node communication
- Automated testing and validation

### [▶ View or download the demonstration video](https://dreamer-26.github.io/ros2-thruster-simulator/)

**Duration:** 1 minute 59 seconds

*The original screen recording has been accelerated for presentation.*

## 14. Author

**Shivayogi Urolagin**

GitHub: [Dreamer-26](https://github.com/Dreamer-26)