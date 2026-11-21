#!/usr/bin/env python3
"""Starter recovery supervisor.

Implement localization-health detection and autonomous recovery here. The
public interfaces and result contract are documented in the task materials.
Do not subscribe to Gazebo ground truth or fault-injection event topics from
the recovery implementation.
"""

import json

import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class RecoverySupervisor(Node):
    """Incomplete state-machine shell supplied to the task solver."""

    def __init__(self) -> None:
        super().__init__('recovery_supervisor')
        self.declare_parameter('map_yaml', '')
        self._state_publisher = self.create_publisher(String, '/recovery/state', 10)
        self._diagnostic_publisher = self.create_publisher(
            String, '/recovery/diagnostics', 10)
        self.create_timer(1.0, self._publish_startup_state)

    def _publish_startup_state(self) -> None:
        payload = {
            'schema_version': 1,
            'sequence': 0,
            'time_sec': self.get_clock().now().nanoseconds / 1e9,
            'state': 'STARTUP',
            'reason': 'recovery_supervisor_not_implemented',
            'scan_map_score': None,
            'covariance_xyyaw': None,
            'recovery_rotation_rad': 0.0,
        }
        self._state_publisher.publish(
            String(data=json.dumps(payload, allow_nan=False)))


def main(args=None) -> None:
    rclpy.init(args=args)
    node = RecoverySupervisor()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
