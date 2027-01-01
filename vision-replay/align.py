"""Offline dual-camera association only. No sockets, action outputs or vehicle API."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Camera:
    frame: int
    sof: int
    eof: int
    logged: int
    valid: bool = True


@dataclass(frozen=True)
class Prediction:
    frame: int
    extra: int
    eof: int
    logged: int
    lanes: tuple
    big: bool
    valid: bool = True


def extract(events):
    """Accept standard LogReader events from one segment. Never read camera images."""
    narrow, wide, models = [], [], []
    for msg in events:
        kind = msg.which()
        if kind in ('narrowRoadCameraState', 'wideRoadCameraState'):
            cam = getattr(msg, kind)
            stream = narrow if kind == 'narrowRoadCameraState' else wide
            stream.append(Camera(cam.frameId, cam.timestampSof, cam.timestampEof,
                                 msg.logMonoTime, msg.valid))
        elif kind == 'modelV2':
            m = msg.modelV2
            models.append(Prediction(m.frameId, m.frameIdExtra, m.timestampEof,
                                     msg.logMonoTime, tuple(m.laneLineProbs), m.big, msg.valid))
    return narrow, wide, models


def audit(narrow, wide, models):
    """One explicit dual-camera recording. Preserve input order and all exclusions."""
    def index(rows):
        table = defaultdict(list)
        for row in rows:
            table[row.frame].append(row)
        return table

    def issues(m, cameras):
        if not m.valid:
            yield 'invalid_model'
        if not (0 < m.eof <= m.logged):
            yield 'model_clock'
        if len(m.lanes) != 4 or not all(isfinite(p) and 0 <= p <= 1 for p in m.lanes):
            yield 'lane_format'
        if len(mi[m.frame]) != 1 or extra_count[m.extra] != 1:
            yield 'duplicate_model_key'
        for name, group in zip(('narrow','wide'), cameras):
            if not group:
                yield 'missing_'+name
            elif len(group) != 1:
                yield 'ambiguous_'+name
            else:
                x = group[0]
                if not x.valid:
                    yield 'invalid_'+name
                if not (0 < x.sof <= x.eof <= x.logged):
                    yield 'clock_'+name
                if max(x.logged,x.eof) > m.logged:
                    yield 'later_'+name
                if name == 'narrow' and x.eof != m.eof:
                    yield 'eof_mismatch'
        if all(len(c)==1 for c in cameras):
            if abs(cameras[0][0].sof-cameras[1][0].sof)>10_000_000:
                yield 'skew'

    ni,wi,mi = map(index,(narrow,wide,models))
    extra_count = Counter(m.extra for m in models)
    failures = Counter()
    counts = {'narrow':len(narrow),'wide':len(wide),'models':len(models),
              'paired_unique':0,'accepted':0,'multiple_reasons':0}
    for name,stream in (('narrow',narrow),('wide',wide),('model',models)):
        counts[name+'_nonmonotone'] = sum(
            a.eof>=b.eof or a.logged>=b.logged or a.frame>=b.frame
            for a,b in zip(stream,stream[1:]))
    counts['model_switches']=sum(a.big!=b.big for a,b in zip(models,models[1:]))
    counts['model_gaps']=sum(b.frame!=a.frame+1 or b.extra!=a.extra+1
                             for a,b in zip(models,models[1:]))
    for m in models:
        pair = ni.get(m.frame,()),wi.get(m.extra,())
        counts['paired_unique'] += all(len(c)==1 for c in pair)
        reasons = set(issues(m,pair))
        failures.update(reasons)
        counts['accepted'] += not reasons
        counts['multiple_reasons'] += len(reasons)>1
    counts['reasons_nonexclusive']=dict(sorted(failures.items()))
    return counts
