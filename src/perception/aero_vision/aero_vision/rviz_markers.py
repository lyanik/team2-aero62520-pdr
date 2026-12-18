"""Convert valid block surface observations into short-lived RViz markers."""

from visualization_msgs.msg import Marker, MarkerArray

from aero_vision.detector import BOX_COLOURS


def make_markers(header, detections):
    """Replace the previous frame's markers and omit invalid 3D observations."""
    result = MarkerArray()
    clear = Marker()
    clear.header = header
    clear.action = Marker.DELETEALL
    result.markers.append(clear)
    for index, item in enumerate(detections):
        position = item.get('position_m')
        if position is None:
            continue
        blue, green, red = BOX_COLOURS.get(item['colour'], (255, 255, 255))
        for namespace, kind in (('block_surface', Marker.SPHERE),
                                ('block_label', Marker.TEXT_VIEW_FACING)):
            marker = Marker()
            marker.header = header
            marker.ns = namespace
            marker.id = index
            marker.action = Marker.ADD
            marker.type = kind
            marker.pose.position.x, marker.pose.position.y, marker.pose.position.z = position
            marker.pose.orientation.w = 1.0
            marker.color.r = red / 255.0
            marker.color.g = green / 255.0
            marker.color.b = blue / 255.0
            marker.color.a = 1.0
            marker.lifetime.sec = 1
            if kind == Marker.SPHERE:
                marker.scale.x = marker.scale.y = marker.scale.z = 0.025
            else:
                marker.pose.position.y -= 0.04
                marker.scale.z = 0.025
                x, y, z = position
                marker.text = (f"{item['colour']} {item['shape']} "
                               f'({x:.2f}, {y:.2f}, {z:.2f}) m')
            result.markers.append(marker)
    return result
