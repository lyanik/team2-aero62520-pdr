"""Select the latest colour frame without waiting for a depth stream."""

from collections import deque


def stamp_ns(message):
    """Return an image's capture timestamp as integer nanoseconds."""
    stamp = message.header.stamp
    return stamp.sec * 1_000_000_000 + stamp.nanosec


class FrameBuffer:
    """Keep one pending colour frame and a bounded set of aligned depth frames."""

    def __init__(self, queue_size=10, slop_sec=0.05):
        """Set the depth history bound and maximum capture-time difference."""
        if queue_size < 1 or slop_sec <= 0:
            raise ValueError('Invalid frame buffer settings')
        self.depths = deque(maxlen=queue_size)
        self.colour = None
        self.slop_ns = round(slop_sec * 1_000_000_000)

    def add_colour(self, message):
        """Replace pending colour and report whether an older frame was dropped."""
        replaced = self.colour is not None
        self.colour = message
        return replaced

    def add_depth(self, message):
        """Remember an aligned depth frame without triggering processing."""
        self.depths.append(message)

    def take(self):
        """Consume latest colour with its closest available, unused depth or None."""
        colour = self.colour
        self.colour = None
        if colour is None:
            return None
        timestamp = stamp_ns(colour)
        candidates = [
            (abs(stamp_ns(depth) - timestamp), index)
            for index, depth in enumerate(self.depths)
            if depth.header.frame_id == colour.header.frame_id
            and depth.width == colour.width and depth.height == colour.height
            and abs(stamp_ns(depth) - timestamp) <= self.slop_ns
        ]
        if not candidates:
            return colour, None
        _, index = min(candidates)
        depth = self.depths[index]
        del self.depths[index]
        return colour, depth
