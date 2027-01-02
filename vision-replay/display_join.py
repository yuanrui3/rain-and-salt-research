"""Offline handoff from two independent display rosters to the existing review inventory."""
from dataclasses import dataclass
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from label_join import Capture
from review_pair import Review, inventory
from support import Key, Schedule
from video_index import Track, Stream, Decoded, audit_track


@dataclass(frozen=True)
class Segment:
    source: str
    logger_segment: int
    schedule: Schedule
    narrow_asset: str
    wide_asset: str


@dataclass(frozen=True)
class Channel:
    track: Track
    cameras: Stream
    indices: Stream
    video: Decoded


@dataclass(frozen=True)
class Picture:
    asset: str
    position: int


@dataclass(frozen=True)
class Display:
    token: str
    narrow: Picture
    wide: Picture


@dataclass(frozen=True)
class Card:
    tick: int
    planned: Display


@dataclass(frozen=True)
class Answer:
    token: str
    review: Review


@dataclass(frozen=True)
class Origin:
    source: str
    logger_segment: int
    replay_segment: str


@dataclass(frozen=True)
class Panel:
    reviewer: str
    displays: tuple
    answers: tuple
    origin: Origin


def _name(x):
    return type(x) is str and bool(x.strip())


def _pictures(channel, segment, role, asset):
    if type(channel) is not Channel or not audit_track(
            channel.track, channel.cameras, channel.indices, channel.video)['consistent']:
        raise ValueError('incomplete video track')
    scope = channel.track.scope
    if ((scope.source, scope.logger_segment, scope.role, channel.track.asset) !=
            (segment.source, segment.logger_segment, role, asset)):
        raise ValueError('wrong source, segment, camera or asset')
    logged = {c.frame:c.logged for c in channel.cameras.rows}
    return {i.position:(i, logged[i.frame]) for i in channel.indices.rows}


def _display(row):
    if type(row) is not Display or not _name(row.token):
        raise ValueError('display identity required')
    for picture in (row.narrow, row.wide):
        if (type(picture) is not Picture or not _name(picture.asset)
                or type(picture.position) is not int or not 0 <= picture.position < 2**32):
            raise ValueError('malformed picture identity')
    return row


def _mapping(rows, kind):
    if type(rows) is not tuple:
        raise ValueError('fixed roster required')
    result = {}
    for r in rows:
        if type(r) is not kind or not _name(r.token) or r.token in result:
            raise ValueError('missing or duplicate card identity')
        result[r.token] = _display(r) if kind is Display else r.review
    return result


def _resolve(segment, keys, cards, narrow, wide):
    if (type(segment) is not Segment or not _name(segment.source)
            or type(segment.logger_segment) is not int or not 0 <= segment.logger_segment < 2**31
            or type(segment.schedule) is not Schedule or segment.schedule.excluded
            or not _name(segment.narrow_asset) or not _name(segment.wide_asset)
            or segment.narrow_asset == segment.wide_asset):
        raise ValueError('independent segment binding required')
    if type(keys) is not tuple or type(cards) is not tuple or not keys:
        raise ValueError('complete schedule required')
    for k in keys:
        if type(k) is not Key:
            raise ValueError('invalid slot')
        k.validate()
    if tuple((k.segment,k.tick) for k in keys) != segment.schedule.keys():
        raise ValueError('replay schedule mismatch')
    available = {k.tick:k.image for k in keys if k.image is not None}
    main = _pictures(narrow,segment,'narrow',segment.narrow_asset)
    extra = _pictures(wide,segment,'wide',segment.wide_asset)
    planned, captures = {}, {}
    for card in cards:
        if type(card) is not Card or type(card.tick) is not int or card.tick not in available:
            raise ValueError('unexpected or repeated slot')
        image = available.pop(card.tick)
        d = _display(card.planned)
        if (d.token in planned or d.narrow.asset != segment.narrow_asset
                or d.wide.asset != segment.wide_asset or d.narrow.position not in main
                or d.wide.position not in extra):
            raise ValueError('unverified card')
        a, left = main[d.narrow.position]
        b, right = extra[d.wide.position]
        if (max(left,right) > image.available or
                (a.frame,b.frame,a.sof,a.eof,b.sof,b.eof) !=
                (image.main,image.wide,image.main_start,image.main_end,image.wide_start,image.wide_end)):
            raise ValueError('picture differs from replay slot or arrived too late')
        planned[d.token] = d
        captures[d.token] = Capture(segment.source,segment.schedule.segment,
                                    a.frame,b.frame,a.sof,a.eof,b.sof,b.eof)
    if available:
        raise ValueError('missing card for a visible pair')
    return planned, captures


def assess(segment, keys, cards, narrow, wide, first, second):
    """Use privately held inputs. Return existing per-slot assessments locally only."""
    planned, captures = _resolve(segment, keys, cards, narrow, wide)
    origin = Origin(segment.source,segment.logger_segment,segment.schedule.segment)
    for p in (first,second):
        if type(p) is not Panel or not _name(p.reviewer):
            raise ValueError('anonymous reviewer tag required')
        if (type(p.origin) is not Origin or not _name(p.origin.source)
                or not _name(p.origin.replay_segment)
                or type(p.origin.logger_segment) is not int or p.origin != origin):
            raise ValueError('review panel belongs to a different segment')
        if _mapping(p.displays, Display) != planned:
            raise ValueError('display does not match card')
    if first.reviewer == second.reviewer:
        raise ValueError('distinct reviewer tags required')
    panels = []
    for p in (first,second):
        answers = _mapping(p.answers, Answer)
        if answers.keys() != planned.keys():
            raise ValueError('incomplete review')
        panels.append(tuple((captures[token], answers[token]) for token in planned))
    return inventory(segment.source, keys, *panels)
