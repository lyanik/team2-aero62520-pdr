# A frame-local observation. index is NOT a persistent tracking ID.
uint32 index
string colour
# Visible 2D silhouette, not a 3D solid classification.
string shape
# Axis-aligned [x, y, width, height] in colour-image pixels.
int32[4] bbox
float64[2] centre_px
uint32 area_px
# position is meaningful ONLY if position_valid is true.
bool position_valid
# Visible-surface sample in the array header's colour optical frame, metres.
# Optical axes: x right, y down, z forward. This is NOT a grasp pose.
geometry_msgs/Point position
# ok, insufficient_depth, unstable_depth, depth_unavailable,
# calibration_unavailable, depth_error
string depth_status
float32 depth_valid_fraction
uint32 depth_samples
