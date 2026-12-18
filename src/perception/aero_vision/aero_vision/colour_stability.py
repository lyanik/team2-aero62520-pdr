"""Confirm colour labels from recent spatially associated observations."""

from collections import Counter, deque
import math


def overlap(first, second):
    """Compute intersection-over-union for pixel [x, y, width, height] boxes."""
    ax, ay, aw, ah = first
    bx, by, bw, bh = second
    width = max(0, min(ax + aw, bx + bw) - max(ax, bx))
    height = max(0, min(ay + ah, by + bh) - max(ay, by))
    intersection = width * height
    return intersection / max(aw * ah + bw * bh - intersection, 1)


class ColourStability:
    """Require recent colour agreement while retaining current-frame geometry.

    Histories associate by box overlap, expire quickly and carry no public
    object identity. Missing observations are never fabricated or replayed.
    """

    def __init__(self, confirmations=4, history_size=5, max_gap=0.4, vote_window=1.0):
        """Set a bounded voting window and maximum spatial-association gap."""
        if (not isinstance(confirmations, int) or not isinstance(history_size, int) or
                not 1 <= confirmations <= history_size or
                not math.isfinite(max_gap) or max_gap <= 0 or
                not math.isfinite(vote_window) or vote_window <= 0):
            raise ValueError('Invalid colour confirmation settings')
        self.confirmations = confirmations
        self.history_size = history_size
        self.max_gap = max_gap
        self.vote_window = vote_window
        self.tracks = []
        self.frame_key = None
        self.last_timestamp = None

    def update(self, detections, timestamp, frame_key=None):
        """Return current measurements with confirmed or explicitly unknown colours."""
        if not math.isfinite(timestamp):
            raise ValueError('Colour history needs a finite timestamp')
        if (frame_key != self.frame_key or
                (self.last_timestamp is not None and timestamp <= self.last_timestamp)):
            self.tracks = []
        self.frame_key = frame_key
        self.last_timestamp = timestamp
        self.tracks = [track for track in self.tracks
                       if timestamp - track['seen'] <= self.max_gap]
        # Reject ambiguous merges/splits instead of transferring a colour
        # history between nearby objects based on detection-list order.
        links = []
        track_links = Counter()
        for index, item in enumerate(detections):
            matches = [key for key, track in enumerate(self.tracks)
                       if overlap(item['bbox'], track['bbox']) >= 0.5]
            links.append(matches)
            track_links.update(matches)
        result = []
        new_tracks = []
        discarded = set()
        for index, item in enumerate(detections):
            matches = links[index]
            if len(matches) == 1 and track_links[matches[0]] == 1:
                track = self.tracks[matches[0]]
            else:
                discarded.update(matches)
                track = {'history': deque(maxlen=self.history_size)}
                new_tracks.append(track)
            track['bbox'] = list(item['bbox'])
            track['seen'] = timestamp
            history = track['history']
            while history and timestamp - history[0][0] > self.vote_window:
                history.popleft()
            history.append((timestamp, item['colour']))
            votes = Counter(colour for _, colour in history)
            winner, count = votes.most_common(1)[0]
            confirmed = count >= self.confirmations and count * 2 > len(history)
            current = dict(item)
            current.update(colour_raw=item['colour'],
                           colour=winner if confirmed else 'unknown',
                           colour_status='confirmed' if confirmed else 'pending',
                           colour_votes=dict(votes))
            result.append(current)
        # Only colour votes and geometry live in histories; no depth, images
        # or past detection dictionaries are retained.
        self.tracks = [track for key, track in enumerate(self.tracks)
                       if key not in discarded] + new_tracks
        return result
