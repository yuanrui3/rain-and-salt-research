"""Inspect one local dual-camera log without assuming an acquisition schedule."""
import argparse
from contextlib import redirect_stdout
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from types import SimpleNamespace
import warnings
sys.path.insert(0, str(Path(__file__).resolve().parent))
from align import extract
from opportunities import coverage


class InputError(ValueError):
    """A local preflight failure with a fixed printable message."""


def example_events():
    """Invented three-opportunity example, with one unreferenced invalid wide view."""
    for i in (1, 2, 3):
        stamp = i * 1_000_000_000
        end = stamp-5_000_000
        for name, offset in (('narrowRoadCameraState', 0), ('wideRoadCameraState', 100)):
            camera = SimpleNamespace(frameId=i+offset, timestampSof=end-4_000_000,
                                     timestampEof=end)
            yield SimpleNamespace(which=lambda k=name:k, logMonoTime=stamp,
                                  valid=not (i==2 and offset==100), **{name:camera})
        if i != 2:
            model = SimpleNamespace(frameId=i, frameIdExtra=i+100, timestampEof=end,
                                    laneLineProbs=(.1,.2,.3,.4), big=False)
            yield SimpleNamespace(which=lambda:'modelV2', logMonoTime=stamp,
                                  valid=True, modelV2=model)


def inventory(events):
    streams = extract(events)
    if not any(streams):
        raise InputError('No camera or model records in this input')
    # Tags scope a single invocation only. There is no cross-file correspondence.
    return coverage('one-input', 'one-segment', *streams)


def local(path, reader, digest=None):
    if digest is not None and (type(digest) is not str or
                               re.fullmatch('[a-fA-F0-9]{64}', digest) is None):
        raise InputError('Expected a SHA256 digest')
    if not path.is_file():
        raise InputError('Expected a regular local file')
    raw = path.read_bytes()
    if not raw:
        raise InputError('Empty bytes cannot be passed to the reader')
    if digest is not None and hashlib.sha256(raw).hexdigest() != digest.lower():
        raise InputError('Local bytes do not match the supplied digest')
    # The decoder can warn during either construction or iteration.
    with warnings.catch_warnings():
        warnings.simplefilter('error', RuntimeWarning)
        return inventory(reader.from_bytes(raw))


def main(argv=None, *, reader=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--example', action='store_true', help='use invented events only')
    mode.add_argument('--local', type=Path, metavar='RLOG', help='one trusted local full segment')
    parser.add_argument('--narrow-main-wide-extra', action='store_true',
                        help='confirm the independently established camera roles')
    parser.add_argument('--sha256', help='compare the input with an independent digest')
    args = parser.parse_args(argv)
    if args.example:
        if args.narrow_main_wide_extra or args.sha256 is not None:
            parser.error('local recording options do not apply to the example')
        result = inventory(example_events())
        tag = 'synthetic'
    else:
        if not args.narrow_main_wide_extra:
            parser.error('confirm the camera roles with --narrow-main-wide-extra')
        try:
            # Keep ordinary Python decoder prints out of the JSON channel.
            with open(os.devnull,'w') as sink, redirect_stdout(sink):
                if reader is None:
                    try:
                        from openpilot.tools.lib.logreader import LogReader as reader
                    except ImportError:
                        parser.error('local mode requires a compatible openpilot Python environment')
                result = local(args.local, reader, args.sha256)
        except InputError as exc:
            parser.error(str(exc))
        except Exception as exc:
            # A decoder exception can contain file names or event contents.
            reason = ('decoder warning' if isinstance(exc, RuntimeWarning)
                      else 'input, decoder or schema error')
            parser.error(reason+'. No inventory produced.')
        tag = 'local'
    print(json.dumps(dict(input=tag, **result), sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
