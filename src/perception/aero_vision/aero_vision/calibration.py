"""Reuse colour calibration without treating it as a per-frame measurement."""


class CalibrationCache:
    """Hold the latest CameraInfo and validate it against each RGB-D pair.

    CameraInfo timestamps need not match image timestamps. Geometry, frame IDs
    and intrinsics still have to describe the camera profile being processed.
    Incoming messages are treated as immutable; a pair keeps its own reference
    when a newer calibration subsequently arrives.
    """

    def __init__(self):
        """Start without calibration; no positions can be produced yet."""
        self.info = None

    def update(self, info):
        """Replace the calibration snapshot on an independent subscription."""
        self.info = info

    def for_pair(self, colour, depth):
        """Return compatible calibration or reject incomplete/wrong geometry."""
        info = self.info
        if info is None:
            raise ValueError('Waiting for colour CameraInfo on camera_info_topic')
        frame = colour.header.frame_id
        if not frame or depth.header.frame_id != frame or info.header.frame_id != frame:
            raise ValueError('Colour/depth/info must share the colour optical frame')
        size = (colour.width, colour.height)
        if size != (depth.width, depth.height) or size != (info.width, info.height):
            raise ValueError('Colour, aligned depth and calibration sizes must match')
        if (info.binning_x > 1 or info.binning_y > 1 or info.roi.x_offset or
                info.roi.y_offset or info.roi.width not in (0, info.width) or
                info.roi.height not in (0, info.height)):
            raise ValueError('Binned/cropped CameraInfo is not supported')
        return info
