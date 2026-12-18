"""Safety supervisor: the single source of /aero/estop (runs on the NUC).

Subscribes:
    /aero/estop_request (std_msgs/Bool)  from the operator panel, True = stop
    /aero/estop_button  (std_msgs/Bool)  optional physical button, True = pressed
Publishes:
    /aero/estop         (std_msgs/Bool)   True = everything must stop. Read by twist_mux (lock),
                                          the arm controller and the mission manager.
    /aero/estop/reason  (std_msgs/String) which sources are asking for the stop, for the panel

Both outputs are latched (reliable + transient local), sent at once on every change and
repeated at ``publish_rate_hz`` so late joiners and lossy Wi-Fi still get the current state.
"""

from aero_operator.estop_logic import EstopLogic
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from rclpy.timer import Timer
from std_msgs.msg import Bool, String

LATCHED = QoSProfile(
    depth=1,
    reliability=ReliabilityPolicy.RELIABLE,
    durability=DurabilityPolicy.TRANSIENT_LOCAL,
)


class SafetySupervisor(Node):
    """Merge e-stop requests and publish one latched /aero/estop."""

    def __init__(self) -> None:
        """Read parameters and set up topics and timers."""
        super().__init__('safety_supervisor')
        self.declare_parameter('start_engaged', True)
        self.declare_parameter('operator_link_timeout_s', 0.0)
        self.declare_parameter('publish_rate_hz', 2.0)
        self.declare_parameter('request_topic', '/aero/estop_request')
        self.declare_parameter('button_topic', '/aero/estop_button')
        self.declare_parameter('estop_topic', '/aero/estop')
        self.declare_parameter('reason_topic', '/aero/estop/reason')

        def p(name: str):
            return self.get_parameter(name).value

        self.logic = EstopLogic(
            start_engaged=p('start_engaged'),
            link_timeout_s=float(p('operator_link_timeout_s')),
        )
        self.estop_pub = self.create_publisher(Bool, p('estop_topic'), LATCHED)
        self.reason_pub = self.create_publisher(String, p('reason_topic'), LATCHED)
        self.create_subscription(Bool, p('request_topic'), self.on_request, LATCHED)
        self.create_subscription(Bool, p('button_topic'), self.on_button, LATCHED)

        self.last_reasons: list[str] | None = None
        # React within 50 ms of a change, and repeat the state at publish_rate_hz.
        self.check_timer: Timer = self.create_timer(0.05, self.check)
        self.repeat_timer: Timer = self.create_timer(
            1.0 / float(p('publish_rate_hz')), self.publish)
        self.check()
        self.get_logger().info(
            'Safety supervisor up. start_engaged=%s, operator_link_timeout_s=%.1f'
            % (p('start_engaged'), float(p('operator_link_timeout_s'))))

    def now(self) -> float:
        """Return the current time in seconds."""
        return self.get_clock().now().nanoseconds * 1e-9

    def on_request(self, msg: Bool) -> None:
        """Handle a request from the operator panel."""
        self.logic.operator_request(msg.data, self.now())
        self.check()

    def on_button(self, msg: Bool) -> None:
        """Handle the physical e-stop button."""
        self.logic.button(msg.data)
        self.check()

    def check(self) -> None:
        """Publish immediately if the decision or its reasons changed."""
        reasons = self.logic.reasons(self.now())
        if reasons != self.last_reasons:
            self.last_reasons = reasons
            if reasons:
                self.get_logger().warn('E-STOP ENGAGED (%s)' % ', '.join(reasons))
            else:
                self.get_logger().info('E-stop released')
            self.publish()

    def publish(self) -> None:
        """Send the current state (also called by the repeat timer)."""
        reasons = self.last_reasons or []
        self.estop_pub.publish(Bool(data=bool(reasons)))
        self.reason_pub.publish(String(data=', '.join(reasons) if reasons else 'released'))


def main(args: list[str] | None = None) -> None:
    """
    Run the safety supervisor.

    :param args: Not used directly by the user, but used by ROS 2 to configure
        certain aspects of the Node.
    """
    try:
        rclpy.init(args=args)
        node = SafetySupervisor()
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    except ExternalShutdownException:
        pass
    except Exception as e:
        print(e)


if __name__ == '__main__':
    main()
