"""One road-camera track, offline metadata only. No video decoder or log access."""
from dataclasses import dataclass
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from align import Camera


@dataclass(frozen=True)
class Scope:
    source: str
    logger_segment: int
    role: str


@dataclass(frozen=True)
class Track:
    scope: Scope
    encoder_segment: int
    asset: str


@dataclass(frozen=True)
class Decoded:
    scope: Scope
    asset: str
    count: int


@dataclass(frozen=True)
class Stream:
    scope: Scope
    rows: tuple


@dataclass(frozen=True)
class Index:
    encoder_segment: int
    position: int
    frame: int
    sof: int
    eof: int
    valid: bool
    codec: str


def _uint(x, width):
    return type(x) is int and 0 <= x < 2**width


def _name(x):
    return type(x) is str and bool(x.strip())


def _check_rows(rows, kind):
    if type(rows) is not tuple:
        raise ValueError('a complete stream tuple is required')
    for x in rows:
        if (type(x) is not kind or not _uint(x.frame,32) or type(x.valid) is not bool
                or not _uint(x.sof,64) or not _uint(x.eof,64) or not 0 < x.sof <= x.eof):
            raise ValueError('malformed frame or exposure')
        if kind is Camera:
            if not _uint(x.logged,64) or x.logged < x.eof:
                raise ValueError('camera message predates capture end')
        elif (not _uint(x.position,32) or not _uint(x.encoder_segment,31)
              or type(x.codec) is not str or x.codec != 'fullHEVC'):
            raise ValueError('expected full-resolution presentation index')


def _ordered(rows, fields):
    for a,b in zip(rows,rows[1:]):
        if any(getattr(a,k) >= getattr(b,k) for k in fields):
            raise ValueError('duplicate or decreasing track metadata')


def audit_track(track, cameras, indices, video):
    """Compare separately supplied camera, index and decoded inventories with a manifest."""
    if (type(track) is not Track or type(video) is not Decoded
            or type(cameras) is not Stream or type(indices) is not Stream):
        raise ValueError('separate inventories required')
    for item in (track,cameras,indices,video):
        s = item.scope
        if (type(s) is not Scope or not _name(s.source) or not _uint(s.logger_segment,31)
                or type(s.role) is not str or s.role not in ('narrow','wide') or s != track.scope):
            raise ValueError('unverified recording or camera role')
    if (not _name(track.asset) or not _name(video.asset) or track.asset != video.asset
            or not _uint(track.encoder_segment,31)
            or type(video.count) is not int or not 0 <= video.count <= 2**32):
        raise ValueError('unverified segment, video asset or count')
    _check_rows(cameras.rows, Camera)
    _check_rows(indices.rows, Index)
    if any(x.encoder_segment != track.encoder_segment for x in indices.rows):
        raise ValueError('encoder segment mismatch')
    ordered = sorted(indices.rows, key=lambda x:x.position)
    _ordered(cameras.rows, ('frame','sof','eof','logged'))
    _ordered(ordered, ('position','frame','sof','eof'))
    a = {x.frame:x for x in cameras.rows}
    b = {x.frame:x for x in ordered}
    common = a.keys() & b.keys()
    bad_time = {i for i in common if (a[i].sof,a[i].eof) != (b[i].sof,b[i].eof)}
    invalid = {i for i in common if not (a[i].valid and b[i].valid)}
    # Do not construct a potentially huge range or compress a missing prefix.
    inside = sum(x.position < video.count for x in ordered)
    matches = len(common - bad_time - invalid)
    return dict(camera_rows=len(a), index_rows=len(b), decoded=video.count,
                camera_only=len(a)-len(common), index_only=len(b)-len(common),
                invalid_pairs=len(invalid), clock_mismatches=len(bad_time),
                metadata_matches=matches, missing_positions=video.count-inside,
                outside_positions=len(b)-inside,
                consistent=0 < matches == len(a) == len(b) == inside == video.count)
