"""Operator panel: big E-STOP button, Release, Start / Stop mission, status (runs on the laptop).

Publishes:
    /aero/estop_request (std_msgs/Bool) True = stop. Starts ENGAGED; press Release to go.
Subscribes:
    /aero/estop         (std_msgs/Bool)   what the safety supervisor actually decided
    /aero/estop/reason  (std_msgs/String) why
    /aero/mission/state (std_msgs/String) mission manager state [type to change to MissionState]
Calls:
    /aero/mission/start, /aero/mission/stop (std_srvs/Trigger)

Keyboard: Space = E-STOP. Needs tkinter (sudo apt install python3-tk).
"""

import time
import tkinter as tk

import rclpy
from rclpy.client import Client
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from rclpy.timer import Timer
from std_msgs.msg import Bool, String
from std_srvs.srv import Trigger

LATCHED = QoSProfile(
    depth=1,
    reliability=ReliabilityPolicy.RELIABLE,
    durability=DurabilityPolicy.TRANSIENT_LOCAL,
)
SUPERVISOR_TIMEOUT_S = 1.5  # supervisor repeats at 2 Hz, so silence longer than this is a fault


class OperatorPanelNode(Node):
    """ROS side of the panel: holds the request and the latest robot state."""

    def __init__(self) -> None:
        """Set up topics, service clients and the 2 Hz repeat."""
        super().__init__('operator_panel')
        self.requested: bool = True  # start engaged
        self.robot_estop: bool | None = None
        self.robot_reason: str = ''
        self.robot_seen: float | None = None
        self.mission_state: str = 'unknown'
        self.req_pub = self.create_publisher(Bool, '/aero/estop_request', LATCHED)
        self.create_subscription(Bool, '/aero/estop', self.on_estop, LATCHED)
        self.create_subscription(String, '/aero/estop/reason', self.on_reason, LATCHED)
        self.create_subscription(String, '/aero/mission/state', self.on_state, 10)
        self.start_cli: Client = self.create_client(Trigger, '/aero/mission/start')
        self.stop_cli: Client = self.create_client(Trigger, '/aero/mission/stop')
        self.repeat_timer: Timer = self.create_timer(0.5, self.send_request)
        self.send_request()

    def set_request(self, engaged: bool) -> None:
        """Change the request and send it straight away."""
        self.requested = engaged
        self.send_request()
        self.get_logger().warn('E-STOP pressed' if engaged else 'Release pressed')

    def send_request(self) -> None:
        """Publish the current request (also repeated by the timer)."""
        self.req_pub.publish(Bool(data=self.requested))

    def on_estop(self, msg: Bool) -> None:
        """Store the supervisor's decision."""
        self.robot_estop = msg.data
        self.robot_seen = time.monotonic()

    def on_reason(self, msg: String) -> None:
        """Store why the robot is stopped."""
        self.robot_reason = msg.data

    def on_state(self, msg: String) -> None:
        """Store the mission state."""
        self.mission_state = msg.data

    def call(self, client: Client, label: str) -> str:
        """Call Start or Stop without blocking the GUI; return a status message."""
        if not client.service_is_ready():
            return '%s: mission_manager not running (no service %s)' % (
                label, client.srv_name)
        future = client.call_async(Trigger.Request())
        future.add_done_callback(lambda f: self.get_logger().info(
            '%s -> %s' % (label, f.result().message if f.result() else 'failed')))
        return '%s sent' % label


class OperatorPanel:
    """Tkinter window around OperatorPanelNode."""

    def __init__(self, node: OperatorPanelNode) -> None:
        """Build the window."""
        self.node = node
        self.root = tk.Tk()
        self.root.title('Team 2 operator panel')
        big = ('Helvetica', 28, 'bold')
        mid = ('Helvetica', 14)
        tk.Button(self.root, text='E-STOP', font=big, bg='#d00000', fg='white',
                  activebackground='#ff2020', height=3, width=14,
                  command=lambda: node.set_request(True)).pack(padx=10, pady=10, fill='x')
        tk.Button(self.root, text='Release e-stop', font=mid, bg='#2e7d32', fg='white',
                  command=lambda: node.set_request(False)).pack(padx=10, pady=4, fill='x')
        row = tk.Frame(self.root)
        row.pack(padx=10, pady=4, fill='x')
        tk.Button(row, text='Start mission', font=mid,
                  command=lambda: self.say(node.call(node.start_cli, 'Start'))
                  ).pack(side='left', expand=True, fill='x')
        tk.Button(row, text='Stop mission', font=mid,
                  command=lambda: self.say(node.call(node.stop_cli, 'Stop'))
                  ).pack(side='left', expand=True, fill='x')
        self.robot_label = tk.Label(self.root, font=('Helvetica', 16, 'bold'))
        self.robot_label.pack(padx=10, pady=6)
        self.mission_label = tk.Label(self.root, font=mid)
        self.mission_label.pack(padx=10)
        self.msg_label = tk.Label(self.root, font=('Helvetica', 11), fg='#555')
        self.msg_label.pack(padx=10, pady=(0, 10))
        self.root.bind('<space>', lambda _e: node.set_request(True))
        self.root.protocol('WM_DELETE_WINDOW', self.root.quit)

    def say(self, text: str) -> None:
        """Show a short message under the status."""
        self.msg_label.config(text=text)

    def tick(self) -> None:
        """Spin ROS briefly and refresh the labels, 20 times a second."""
        rclpy.spin_once(self.node, timeout_sec=0)
        n = self.node
        if n.robot_seen is None or time.monotonic() - n.robot_seen > SUPERVISOR_TIMEOUT_S:
            text, colour = 'NO CONTACT with safety supervisor', '#e65100'
        elif n.robot_estop:
            text, colour = 'ROBOT STOPPED (%s)' % n.robot_reason, '#d00000'
        else:
            text, colour = 'Robot free to move', '#2e7d32'
        self.robot_label.config(text=text, fg=colour)
        self.mission_label.config(text='Mission: %s' % n.mission_state)
        self.root.after(50, self.tick)

    def run(self) -> None:
        """Start the GUI loop."""
        self.tick()
        self.root.mainloop()


def main(args: list[str] | None = None) -> None:
    """
    Run the operator panel.

    :param args: Not used directly by the user, but used by ROS 2 to configure
        certain aspects of the Node.
    """
    try:
        rclpy.init(args=args)
        node = OperatorPanelNode()
        OperatorPanel(node).run()
    except KeyboardInterrupt:
        pass
    except ExternalShutdownException:
        pass
    except Exception as e:
        print(e)


if __name__ == '__main__':
    main()
