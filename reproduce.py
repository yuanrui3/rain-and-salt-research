"""Verify the public package, refit the models and compare reported outcomes."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import numpy as np

ROOT = Path(__file__).resolve().parent
NUMBER = re.compile(r"(?<![\w.])[-+]?(?:\d+\.\d*|\.\d+|\d+)(?:e[-+]?\d+)?(?![\w.])", re.I)
ENV = {**os.environ, "PYTHONUTF8": "1", "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1",
       "MKL_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1"}


def check_files():
    verified = []
    for row in (ROOT / "SHA256SUMS").read_text(encoding="utf8").splitlines():
        digest, name = row.split("  ", 1)
        path = ROOT / name
        if (path.is_symlink() or not path.resolve().is_relative_to(ROOT)
                or Path(name).is_absolute() or ".." in Path(name).parts):
            raise ValueError(f"Unexpected path {name}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"File differs from release: {name}")
        verified.append(name)
    if not verified or len(set(verified)) != len(verified):
        raise ValueError("Empty or duplicate checksum entry")
    print(f"PASS  {len(verified)} release files", flush=True)
    return verified


def compare_lines(actual, expected, name):
    if name in ('hodge/scores.txt', 'hodge/spatial.svg', 'hodge/normal_bound.txt', 'hodge/visit.svg',
                'hodge/strip.txt', 'hodge/strip.svg', 'hodge/seek.svg', 'observations/probe.svg',
                'normal-geometry/fixed.txt', 'normal-geometry/fixed.svg',
                'hodge/pole_sites.svg', 'hodge/pole_radius.svg',
                'hodge/profile.txt', 'hodge/offsets.txt', 'hodge/offsets.svg', 'hodge/swaps.svg',
                'hodge/reencode.txt',
                'split/inventory.txt', 'split/counts.txt', 'split/design.svg', 'split/resolution.txt',
                'article/schedule.txt',
                'transport/sheet.txt', 'transport/site.svg', 'transport/offsets.txt',
                'selector/positions.svg', 'selector/allocation.txt',
                'rainfall-memory/normals.svg', 'observability/footprint.svg', 'texture/offsets.svg', 'dune/recount.txt', 'observability/turn.svg', 'deletion/overlap.txt', 'return-grid/predictions.txt', 'return-grid/scores.txt', 'return-grid/ranges.svg',
                'normal-tilt/results.txt', 'penalties/design.svg', 'spill/transfer.svg',
                'spill/gate.svg', 'spill/clock.svg', 'spill/chord.svg', 'spill/ranking.svg',
                'spill/hinge.svg', 'spill/drops.svg', 'staf/visits.svg', 'fold-choice/precision.svg', 'frost-code/paths.svg',
                'spill/datum.txt', 'acquisition/phase.svg'):
        if actual != expected:
            raise ValueError(f'{name} exact reproduction failed')
        return
    if name in ('availability/results.txt', 'surveys/results.txt', 'drying/results.txt', 'memory/separation.txt',
                'availability/boundary.txt', 'contact/witness.txt', 'contact/rounded.txt', 'contact/gaps.txt',
                'interaction/carryover.txt', 'interaction/balance.txt', 'interaction/derived.txt',
                'interaction/pairing.txt',
                'observability/shared.txt',
                'contact/offset.txt', 'contact/slopes.txt', 'contact/paired.txt',
                'contact/track.txt', 'contact/wheel_scan.txt',
                'contact/lag.txt',
                'display/results.txt',
                'moments/risk.svg',
                'snow-angle/counts.txt', 'angular-shape/counts.txt', 'joint-shape/counts.txt',
                'cross-view/counts.txt', 'receiver/results.txt',
                'aperture-balance/results.txt', 'aperture-balance/sensitivity.svg',
                'centroid/results.txt',
                'site-link/results.txt',
                'shift/limits.svg',
                'shared-shift/results.txt', 'shared-shift/alignment.svg', 'shared-shift/detail.svg',
                'registration-law/results.txt', 'registration-law/dependence.svg',
                'registration-law/expected.txt', 'registration-law/means.svg',
                'area-average/results.txt', 'area-average/width.svg', 'area-average/widths.txt',
                'area-average/lit.svg', 'area-average/joint.txt',
                'schedule-pairs/pairing.svg',
                'flag-reliability/thresholds.svg',
                'reachable/threshold.svg',
                'deletion/deletion.svg',
                'soil-colour/intervals.svg', 'soil-colour/results.txt',
                'repeat-support/results.txt',
                'shift/precision.txt',
                'drift-terms/allocation.svg',
                'offset-sweep/share.svg',
                'traffic/volumes.svg', 'traffic/results.txt',
                'traffic-spectrum/visits.svg',
                'frost-line/floor.svg',
                'pass-direction/results.txt', 'pass-direction/offset.svg',
                'contact/return.svg', 'contact/zones.txt', 'contact/common.svg',
                'contact/position.svg', 'contact/position.txt', 'contact/risk.txt',
                'contact/slope.txt', 'contact/cover.txt',
                'contact/admissible_summary.txt', 'contact/admissible.svg',
                'contact/continuation.txt', 'contact/continuation_summary.txt',
                'contact/transfer_summary.txt', 'contact/transfer.svg',
                'contact/timing.txt', 'contact/missing.txt', 'penalties/trace.txt', 'penalties/grid.txt',
                'calibration/clipping.txt',
                'availability/stopping.txt',
                'availability/assignment.txt', 'availability/assignment.svg', 'availability/crossing.txt',
                'availability/variance.txt', 'penalties/counts.txt', 'penalties/test_threshold.txt',
                'penalties/exclusions.txt', 'penalties/paired.svg', 'penalties/stages.svg',
                'penalties/tails.svg', 'penalties/archive.txt',
                'development/interpretation.txt', 'development/shared.svg', 'chronology/weights.txt'):
        if actual.splitlines() != expected.splitlines():
            raise ValueError(f'{name} exact report changed')
        return
    # The reference replay measures changes smaller than the general fit tolerance.
    precise = name in ('inverse-cost/results.txt', 'integration/results.txt',
                       'development/results.txt', 'highlights/results.txt',
                       'contact/results.txt', 'subdivision/results.txt',
                       'observations/results.txt', 'relighting/results.txt',
                       'penalties/weather.txt', 'restart/results.txt', 'memory/results.txt',
                       'forecast/results.txt', 'forecast/signs.txt', 'chronology/results.txt',
                       'sensitivity/results.txt', 'sensitivity/transfer.txt', 'sensitivity/omit.txt',
                       'sensitivity/identity.txt',
                       'motion/results.txt', 'motion/returns.txt')
    atol, rtol = (1.01e-9, 0.) if precise else (2e-6, 1e-5)
    if name in ('acquisition/results.txt', 'acquisition/speed.txt', 'acquisition/spatial.txt',
                'acquisition/inverse.txt', 'penalties/codes.txt', 'penalties/table.txt'):
        atol, rtol = 1e-10, 0.
    if name in ('penalties/packing.txt', 'penalties/tail_scores.txt'):
        atol, rtol = 1e-14, 0.
    if name in ('contact/return_loss.txt', 'contact/appearance.txt', 'contact/common_loss.txt'):
        atol, rtol = 1e-12, 0.
    if name in ('display/balanced.txt', 'display/mixtures.txt', 'display/sharing.txt'):
        atol, rtol = 1e-12, 0.
    if name in ('hodge/pair_light.txt','hodge/pair_light_decisions.txt'):
        atol, rtol = 3e-14, 0.
    if name in ('hodge/pair_scores.txt','hodge/pair_decisions.txt','hodge/decoder.txt','hodge/visit.txt',
                'hodge/pole.txt','hodge/pole_sites.txt'):
        atol, rtol = 2e-14, 0.
    if name == 'hodge/circle.txt':
        atol, rtol = 1e-14, 0.
    if name in ('hodge/rank.txt','hodge/swap.txt'):
        atol, rtol = 1e-17, 0.
    if name == 'coverage/results.txt':
        atol, rtol = 1e-10, 0.
    if name == 'offset-sweep/binary.txt':
        atol, rtol = 1e-8, 0.
    if name in ('drift-terms/results.txt', 'path-bounds/results.txt', 'shift/results.txt'):
        atol, rtol = 1e-14, 0.
    if name in ('reachable/results.txt','reachable/transmission.txt','offset-sweep/results.txt'):
        atol, rtol = 1e-12, 0.
    if name in ('sampling/results.txt','moments/results.txt'):
        atol, rtol = 1e-10, 1e-12
    if name in ('penalties/nonlinear.txt', 'normal-geometry/results.txt', 'frost-code/results.txt',
                'normal-geometry/lamp.txt',
                'frost-code/signed.txt', 'frost-code/drift.txt'):
        atol, rtol = 1e-12, 0.
    if name in ('deletion/scores.txt', 'deletion/summary.txt',
                'fold-choice/scores.txt', 'fold-choice/summary.txt'):
        atol, rtol = 1.01e-9, 0.
    if name == 'penalties/influence.txt':
        atol, rtol = 1e-14, 1e-9
    if name == 'penalties/stages.txt':
        atol, rtol = 1e-15, 1e-9
    if name in ('area-average/lit.txt','area-average/storm.txt'):
        atol, rtol = 1e-14, 0.
    if name in ('acquisition/finite.txt','acquisition/shutter.svg'):
        atol, rtol = 1e-10, 0.
    if name in ('acquisition/trailing.txt','acquisition/window.txt'):
        atol, rtol = 1e-14, 0.
    if name in ('texture/replay.txt','texture/offsets.txt','selector/scores.txt'):
        atol, rtol = 1e-12, 0.
    if name == 'texture/results.txt':
        atol, rtol = 1e-10, 0.
    if name == 'texture/pilot.txt':
        atol, rtol = 1.1e-8, 0.
    if name in ('visibility/results.txt', 'observability/traces.txt', 'observability/rates.txt'):
        atol, rtol = 1e-12, 0.
    if name in ('spill/ranking.txt','spill/hinge.txt','spill/concavity.txt'):
        atol, rtol = 1e-14, 1e-10
    if name in ('spill/shore.txt','spill/gate.txt','spill/response.txt','spill/chord.txt'):
        atol, rtol = 1e-12, 0.
    if name == 'trampling/readout.txt':
        atol, rtol = 2e-14, 6e-12
    if name == 'reachable/origin.txt':
        atol, rtol = 1e-18, 1e-8
    if name in ('cancellation/results.txt', 'schedule-pairs/results.txt',
                'flag-reliability/results.txt', 'flag-reliability/spatial.txt'):
        atol, rtol = 1e-12, 0.
    a, b = actual.splitlines(), expected.splitlines()
    if name in ('metrics.txt', 'dynamics/results.txt'):
        # Numeric library versions are informational.
        for lines in (a,b):
            lines[0] = re.sub(r'NumPy [^, ]+', 'NumPy VERSION', lines[0])
    if name == 'materials/results.txt':
        # The original training output includes per-file digests, checked separately.
        a,b = a[5:],b[5:]
    if len(a) != len(b):
        raise ValueError(f'{name} line count changed')
    for i, (got, wanted) in enumerate(zip(a,b),1):
        if got == wanted:
            continue
        if NUMBER.sub('#', got).split() != NUMBER.sub('#', wanted).split():
            raise ValueError(f'{name} row {i} changed: {got!r} vs {wanted!r}')
        np.testing.assert_allclose(np.array(NUMBER.findall(got), float),
                                   np.array(NUMBER.findall(wanted), float),
                                   atol=atol, rtol=rtol, err_msg=f'{name} row {i}')


def execute(work, script, *args, report=None):
    result = subprocess.run([sys.executable, '-B', script, *args], cwd=work,
                            env=ENV, stdout=subprocess.PIPE, encoding='utf8', check=True)
    if report:
        compare_lines(result.stdout, (ROOT / report).read_text(encoding='utf8'), report)
    print(f'PASS  {script}', flush=True)


def compare_fit(work, name):
    # Compare numeric arrays instead of ZIP bytes, then replay the pinned snapshots.
    with np.load(work/name, allow_pickle=False) as fitted, np.load(ROOT/name, allow_pickle=False) as saved:
        if set(fitted.files) != set(saved.files):
            raise ValueError(f'Unexpected arrays in {name}')
        for key in saved.files:
            a,b = fitted[key], saved[key]
            if b.dtype.kind == 'f':
                np.testing.assert_allclose(a, b, atol=2e-6, rtol=1e-5, err_msg=f'{name} {key}')
            else:
                np.testing.assert_array_equal(a, b)
    shutil.copyfile(ROOT/name, work/name)
    print(f"PASS  refitted {name}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-only', action='store_true', help='Check files without running any models')
    options = parser.parse_args()
    if sys.flags.optimize:
        raise SystemExit("Run with assertions enabled")
    names = check_files()
    if options.verify_only:
        return
    with tempfile.TemporaryDirectory(prefix='rain-salt-') as d:
        work = Path(d)
        for name in names:
            (work/name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT/name, work/name)
        execute(work, 'fit.py', 'pairs.jsonl', report='metrics.txt')
        execute(work, 'refine.py', 'pairs.jsonl', 'finer.jsonl', report='numerics.txt')
        (work/'dynamics/predictions.npz').unlink()
        execute(work, 'dynamics/stream.py', report='dynamics/results.txt')
        compare_fit(work, 'dynamics/predictions.npz')
        (work/'materials/calibration.npz').unlink()
        execute(work, 'materials/train.py')
        compare_fit(work, 'materials/calibration.npz')
        for script, report in [('materials/check.py', 'materials/results.txt'),
                               ('coupled/run.py', 'coupled/results.txt'),
                               ('coupled/melt.py', 'coupled/melt.txt'),
                               ('transition/rollout.py', 'transition/results.txt'),
                               ('shelter/check.py', 'shelter/results.txt'),
                               ('lookup/trial.py', 'lookup/results.txt')]:
            execute(work, script, report=report)
        execute(work, 'scope/check.py', report='scope/results.txt')
        execute(work, 'scope/test_margins.py')
        execute(work, 'scope/test_reduced.py')
        execute(work, 'scope/reduced.py')
        execute(work, 'penalties/verify.py', report='penalties/results.txt')
        execute(work, 'penalties/test_tails.py')
        execute(work, 'deletion/partition.py')
        execute(work, 'soil-colour/test_shape.py')
        execute(work, 'soil-colour/extract.py')
        execute(work, 'soil-colour/test_groups.py')
        execute(work, 'soil-colour/report.py', report='soil-colour/results.txt')
        execute(work, 'soil-colour/figure.py', report='soil-colour/intervals.svg')
        execute(work, 'soil-colour/tables.py')
        execute(work, 'soil-colour/test_report.py')
        execute(work, 'frost-line/test_geometry.py')
        execute(work, 'frost-line/test_report.py')
        execute(work, 'frost-line/test_floor.py')
        execute(work, 'frost-line/test_directions.py')
        execute(work, 'frost-line/floor_figure.py', report='frost-line/floor.svg')
        execute(work, 'frost-line/test_floor_report.py')
        execute(work, 'frost-line/test_order.py')
        execute(work, 'frost-line/test_temperature.py')
        execute(work, 'frost-line/test_trend.py')
        execute(work, 'frost-line/test_trend_audit.py')
        execute(work, 'frost-line/test_trend_table.py')
        execute(work, 'frost-line/test_trend_report.py')
        execute(work, 'frost-line/test_skip.py')
        execute(work, 'frost-line/test_skip_audit.py')
        execute(work, 'frost-line/test_skip_table.py')
        execute(work, 'frost-line/test_skip_report.py')
        execute(work, 'article/test_time_gaps.py')
        execute(work, 'frost-line/test_order_report.py')
        execute(work, 'rainfall-memory/bounds.py')
        execute(work, 'rainfall-memory/test_triplets.py')
        execute(work, 'rainfall-memory/test_archive.py')
        execute(work, 'rainfall-memory/test_identifiers.py')
        execute(work, 'rainfall-memory/test_boxes.py')
        execute(work, 'rainfall-memory/test_report.py')
        execute(work, 'rainfall-memory/test_table.py')
        execute(work, 'rainfall-memory/test_updates.py')
        execute(work, 'rainfall-memory/test_forecast.py')
        execute(work, 'rainfall-memory/check_forecast.py')
        execute(work, 'rainfall-memory/relief_normals.py')
        execute(work, 'rainfall-memory/normal_figure.py', report='rainfall-memory/normals.svg')
        execute(work, 'repeat-support/test_matching.py')
        execute(work, 'repeat-support/test_ledger.py')
        execute(work, 'repeat-support/ledger.py', report='repeat-support/results.txt')
        execute(work, 'repeat-support/test_report.py')
        execute(work, 'subdivision/compare.py', report='subdivision/results.txt')
        execute(work, 'subdivision/verify.py')
        execute(work, 'observations/study.py', report='observations/results.txt')
        execute(work, 'observations/verify.py')
        execute(work, 'observations/test_aliasing.py')
        execute(work, 'observations/test_probe.py')
        execute(work, 'observations/probe_figure.py', report='observations/probe.svg')
        execute(work, 'penalties/study.py', report='penalties/weather.txt')
        execute(work, 'penalties/design_figure.py', report='penalties/design.svg')
        execute(work, 'penalties/audit.py')
        execute(work, 'penalties/trace.py', report='penalties/trace.txt')
        execute(work, 'penalties/packing.py', report='penalties/packing.txt')
        execute(work, 'penalties/influence.py', report='penalties/influence.txt')
        execute(work, 'penalties/verify_influence.py', report='penalties/exclusions.txt')
        execute(work, 'deletion/refit.py', report='deletion/scores.txt')
        execute(work, 'deletion/summarize.py', report='deletion/summary.txt')
        execute(work, 'deletion/rebuild.py')
        execute(work, 'penalties/test_tail_report.py')
        execute(work, 'penalties/tail_report.py', report='penalties/tail_scores.txt')
        execute(work, 'penalties/verify_tails.py')
        execute(work, 'penalties/plot_tails.py', report='penalties/tails.svg')
        execute(work, 'penalties/test_tail_claims.py')
        execute(work, 'penalties/test_archive.py')
        execute(work, 'penalties/archive.py', report='penalties/archive.txt')
        execute(work, 'penalties/verify_archive.py')
        execute(work, 'deletion/test_report.py')
        execute(work, 'deletion/figure.py', report='deletion/deletion.svg')
        execute(work, 'deletion/test_figure.py')
        execute(work, 'deletion/overlap.py')
        execute(work, 'deletion/test_link_overlap.py')
        execute(work, 'deletion/link_overlap.py', report='deletion/overlap.txt')
        execute(work, 'deletion/audit_overlap.py')
        execute(work, 'fold-choice/score.py', report='fold-choice/scores.txt')
        execute(work, 'fold-choice/summary.py', report='fold-choice/summary.txt')
        execute(work, 'fold-choice/audit.py')
        execute(work, 'fold-choice/test_report.py')
        execute(work, 'fold-choice/precision_figure.py', report='fold-choice/precision.svg')
        execute(work, 'fold-choice/test_precision.py')
        execute(work, 'state-metric/forms.py')
        execute(work, 'state-metric/certificate.py')
        execute(work, 'state-metric/replay.py')
        execute(work, 'state-metric/test_report.py')
        execute(work, 'penalties/paired_figure.py', report='penalties/paired.svg')
        execute(work, 'penalties/test_scores.py')
        execute(work, 'schedule-pairs/test_budget.py')
        execute(work, 'schedule-pairs/test_inputs.py')
        execute(work, 'schedule-pairs/inputs.py')
        execute(work, 'schedule-pairs/test_score.py')
        execute(work, 'schedule-pairs/score.py', report='schedule-pairs/results.txt')
        execute(work, 'schedule-pairs/check_results.py')
        execute(work, 'schedule-pairs/figure.py', report='schedule-pairs/pairing.svg')
        execute(work, 'penalties/stages.py', report='penalties/stages.txt')
        execute(work, 'coverage/test_mask_scores.py')
        execute(work, 'coverage/test_render.py')
        execute(work, 'coverage/measure.py', report='coverage/results.txt')
        execute(work, 'coverage/test_tables.py')
        execute(work, 'visibility/test_inputs.py')
        execute(work, 'visibility/test_steps.py')
        execute(work, 'visibility/test_scores.py')
        execute(work, 'visibility/test_tables.py')
        execute(work, 'visibility/test_readout.py')
        execute(work, 'visibility/test_replay.py')
        execute(work, 'visibility/measure.py', report='visibility/results.txt')
        execute(work, 'penalties/verify_stages.py')
        execute(work, 'normal-geometry/test_bounds.py')
        execute(work, 'normal-geometry/test_geometry.py')
        execute(work, 'normal-geometry/score.py', report='normal-geometry/results.txt')
        execute(work, 'normal-geometry/test_report.py')
        execute(work, 'normal-geometry/test_hemisphere.py')
        execute(work, 'normal-geometry/test_lamp_decimal.py')
        execute(work, 'normal-geometry/test_lamp_score.py')
        execute(work, 'normal-geometry/test_grazing.py')
        execute(work, 'normal-geometry/lamp_score.py', report='normal-geometry/lamp.txt')
        execute(work, 'normal-geometry/test_lamp_report.py')
        execute(work, 'normal-geometry/test_fixed_disk.py')
        execute(work, 'normal-geometry/test_fixed_matrix.py')
        execute(work, 'normal-geometry/fixed_score.py', report='normal-geometry/fixed.txt')
        execute(work, 'normal-geometry/fixed_audit.py')
        execute(work, 'normal-geometry/test_sky.py')
        execute(work, 'normal-geometry/test_assignment.py')
        execute(work, 'normal-geometry/test_assign_score.py')
        execute(work, 'normal-geometry/test_assign_pipeline.py')
        execute(work, 'normal-geometry/test_assign_report.py')
        execute(work, 'normal-geometry/assign_score.py', report='normal-geometry/assign.txt')
        execute(work, 'normal-geometry/assign_check.py')
        execute(work, 'normal-geometry/assign_figure.py', report='normal-geometry/assign.svg')
        execute(work, 'normal-geometry/test_assign_tables.py')
        execute(work, 'normal-geometry/test_local_bound.py')
        execute(work, 'normal-geometry/test_local_geometry.py')
        execute(work, 'normal-geometry/test_local_verify.py')
        execute(work, 'normal-geometry/local_verify.py')
        execute(work, 'normal-geometry/local_replay.py')
        execute(work, 'normal-geometry/test_local_display.py')
        execute(work, 'normal-geometry/test_local_report.py')
        execute(work, 'normal-geometry/fixed_figure.py', report='normal-geometry/fixed.svg')
        execute(work, 'normal-geometry/test_fixed_report.py')
        execute(work, 'normal-geometry/test_loop.py')
        execute(work, 'normal-geometry/test_cap.py')
        execute(work, 'normal-geometry/test_frame.py')
        execute(work, 'frost-code/test_coverage.py')
        execute(work, 'frost-code/test_state.py')
        execute(work, 'frost-code/test_partition.py')
        execute(work, 'frost-code/test_storage.py')
        execute(work, 'frost-code/score.py', report='frost-code/results.txt')
        execute(work, 'frost-code/check_codes.py')
        execute(work, 'frost-code/test_results.py')
        execute(work, 'frost-code/test_signed.py')
        execute(work, 'frost-code/test_stream.py')
        execute(work, 'frost-code/signed.py', report='frost-code/signed.txt')
        execute(work, 'frost-code/test_signed_report.py')
        execute(work, 'frost-code/test_drift_bound.py')
        execute(work, 'frost-code/test_reduction.py')
        execute(work, 'frost-code/drift.py', report='frost-code/drift.txt')
        execute(work, 'frost-code/audit_drift.py')
        execute(work, 'frost-code/test_drift_report.py')
        execute(work, 'frost-code/paths.py', report='frost-code/paths.svg')
        execute(work, 'frost-code/test_paths.py')
        execute(work, 'penalties/counts.py', report='penalties/counts.txt')
        execute(work, 'penalties/grid.py', report='penalties/grid.txt')
        execute(work, 'penalties/verify_grid.py')
        execute(work, 'reachable/test_identity.py')
        execute(work, 'reachable/test_reflection.py')
        execute(work, 'reachable/test_nearby.py')
        execute(work, 'reachable/test_threshold_band.py')
        execute(work, 'reachable/origin.py', report='reachable/origin.txt')
        execute(work, 'reachable/rescore_origin.py')
        execute(work, 'reachable/near_figure.py', report='reachable/threshold.svg')
        execute(work, 'reachable/test_transmission.py')
        execute(work, 'reachable/transmit.py', report='reachable/transmission.txt')
        execute(work, 'reachable/check_transmission.py')
        execute(work, 'reachable/surface.py')
        execute(work, 'reachable/experiment.py', report='reachable/results.txt')
        execute(work, 'reachable/audit.py')
        execute(work, 'drift-terms/test_terms.py')
        execute(work, 'drift-terms/ambiguity.py')
        execute(work, 'path-bounds/synthetic.py')
        execute(work, 'drift-terms/integral.py')
        execute(work, 'drift-terms/measure.py', report='drift-terms/results.txt')
        execute(work, 'drift-terms/audit.py')
        execute(work, 'path-bounds/test_envelope.py')
        execute(work, 'path-bounds/envelope.py', report='path-bounds/results.txt')
        execute(work, 'path-bounds/audit.py')
        execute(work, 'path-bounds/test_table.py')
        execute(work, 'drift-terms/figure.py', report='drift-terms/allocation.svg')
        execute(work, 'offset-sweep/test_offsets.py')
        execute(work, 'offset-sweep/test_scan.py')
        execute(work, 'offset-sweep/measure.py', report='offset-sweep/results.txt')
        execute(work, 'offset-sweep/audit.py')
        execute(work, 'offset-sweep/test_binary.py')
        execute(work, 'offset-sweep/binary.py', report='offset-sweep/binary.txt')
        execute(work, 'offset-sweep/figure.py', report='offset-sweep/share.svg')
        execute(work, 'penalties/codes.py', report='penalties/codes.txt')
        execute(work, 'penalties/table.py', report='penalties/table.txt')
        execute(work, 'penalties/test_table.py')
        execute(work, 'penalties/test_threshold.py', report='penalties/test_threshold.txt')
        execute(work, 'penalties/nonlinear.py', report='penalties/nonlinear.txt')
        execute(work, 'penalties/stage_figure.py', report='penalties/stages.svg')
        execute(work, 'shelter/verify.py')
        execute(work, 'exposure/study.py', '--check')
        execute(work, 'likelihood/check_noise.py', report='likelihood/results.txt')
        execute(work, 'exposure/verify.py')
        execute(work, 'inverse-cost/compare.py', report='inverse-cost/results.txt')
        execute(work, 'inverse-cost/verify.py')
        execute(work, 'integration/replay.py', report='integration/results.txt')
        execute(work, 'development/study.py', report='development/results.txt')
        execute(work, 'development/interpretation.py', report='development/interpretation.txt')
        execute(work, 'development/figure.py', report='development/shared.svg')
        execute(work, 'observability/test_validate.py', report='observability/results.txt')
        execute(work, 'observability/test_quartet.py')
        execute(work, 'observability/hidden.py')
        execute(work, 'observability/test_trace.py')
        execute(work, 'observability/test_trace_sensitivity.py')
        execute(work, 'observability/test_rate.py')
        execute(work, 'observability/test_rate_site.py')
        execute(work, 'observability/trace_sensitivity.py', report='observability/traces.txt')
        execute(work, 'observability/test_rate_comparison.py')
        execute(work, 'observability/rate_comparison.py', report='observability/rates.txt')
        execute(work, 'observability/audit_rates.py')
        execute(work, 'observability/check_rate_report.py')
        execute(work, 'observability/test_tangent_bound.py')
        execute(work, 'observability/turn_figure.py', report='observability/turn.svg')
        execute(work, 'observability/test_turn_figure.py')
        execute(work, 'texture/pilot.py', report='texture/pilot.txt')
        execute(work, 'texture/test_blocks.py')
        execute(work, 'texture/test_storage.py')
        execute(work, 'texture/measure.py', report='texture/results.txt')
        execute(work, 'texture/audit.py')
        execute(work, 'texture/test_contrast.py')
        execute(work, 'texture/test_registered.py')
        execute(work, 'texture/test_replay.py')
        execute(work, 'texture/replay.py', report='texture/replay.txt')
        execute(work, 'texture/check_replay.py')
        execute(work, 'texture/test_origins.py')
        execute(work, 'texture/test_offset_scores.py')
        execute(work, 'texture/offset_scores.py', report='texture/offsets.txt')
        execute(work, 'texture/check_offsets.py')
        execute(work, 'selector/test_stream.py')
        execute(work, 'selector/test_study.py')
        execute(work, 'selector/test_report.py')
        execute(work, 'selector/study.py', report='selector/scores.txt')
        execute(work, 'selector/audit_report.py')
        execute(work, 'selector/allocation.py', report='selector/allocation.txt')
        execute(work, 'selector/test_allocation.py')
        execute(work, 'selector/position_figure.py', report='selector/positions.svg')
        execute(work, 'selector/test_article.py')
        execute(work, 'hodge/test_edge_code.py')
        execute(work, 'hodge/check_writer.py')
        execute(work, 'hodge/test_trace.py')
        execute(work, 'hodge/test_normal_pair.py')
        execute(work, 'hodge/test_pair_reader.py')
        execute(work, 'hodge/test_pair_score.py')
        execute(work, 'hodge/pair_score.py', report='hodge/pair_scores.txt')
        execute(work, 'hodge/pair_decisions.py', report='hodge/pair_decisions.txt')
        execute(work, 'hodge/pair_audit.py')
        execute(work, 'hodge/pair_example.py')
        execute(work, 'hodge/test_pair_report.py')
        execute(work, 'hodge/decoder_cross.py', report='hodge/decoder.txt')
        execute(work, 'hodge/decoder_audit.py')
        execute(work, 'hodge/test_decoder_cross.py')
        execute(work, 'hodge/decoder_figure.py', report='hodge/decoder.svg')
        execute(work, 'hodge/test_decoder_report.py')
        execute(work, 'hodge/test_pair_light_controls.py')
        execute(work, 'hodge/test_diffuse_control.py')
        execute(work, 'hodge/test_pair_light_score.py')
        execute(work, 'hodge/pair_light_score.py', report='hodge/pair_light.txt')
        execute(work, 'hodge/pair_light_decisions.py', report='hodge/pair_light_decisions.txt')
        execute(work, 'hodge/pair_light_audit.py')
        execute(work, 'hodge/pair_light_figure.py', report='hodge/pair_light.svg')
        execute(work, 'hodge/test_pair_light_report.py')
        execute(work, 'hodge/test_visit_stream.py')
        execute(work, 'hodge/test_visit_boundary.py')
        execute(work, 'hodge/test_visit_score.py')
        execute(work, 'hodge/test_visit_identity.py')
        execute(work, 'hodge/test_visit_example.py')
        execute(work, 'hodge/test_visit_lattice.py')
        execute(work, 'hodge/test_visit_verify.py')
        execute(work, 'hodge/test_visit_table.py')
        execute(work, 'hodge/visit_score.py', report='hodge/visit.txt')
        execute(work, 'hodge/visit_verify.py')
        execute(work, 'hodge/visit_figure.py', report='hodge/visit.svg')
        execute(work, 'hodge/test_visit_report.py')
        execute(work, 'hodge/test_pole_mask.py')
        execute(work, 'hodge/test_pole_score.py')
        execute(work, 'hodge/test_pole_table.py')
        execute(work, 'hodge/pole_score.py', report='hodge/pole.txt')
        execute(work, 'hodge/pole_verify.py')
        execute(work, 'hodge/pole_sites.py', report='hodge/pole_sites.txt')
        execute(work, 'hodge/pole_figure.py', report='hodge/pole_sites.svg')
        execute(work, 'hodge/pole_radius.py', report='hodge/pole_radius.svg')
        execute(work, 'hodge/test_pole_radius.py')
        execute(work, 'hodge/test_pole_report.py')
        execute(work, 'hodge/test_error_circle.py')
        execute(work, 'hodge/chord_figure.py', report='hodge/chord.svg')
        execute(work, 'hodge/test_chord_floor.py')
        execute(work, 'hodge/test_fold.py')
        execute(work, 'hodge/test_fold_archive.py')
        execute(work, 'hodge/fold_archive.py', 'verify', report='hodge/fold.txt')
        execute(work, 'hodge/fold_figure.py', report='hodge/fold.svg')
        execute(work, 'hodge/fold_replay.py')
        execute(work, 'hodge/test_fold_replay.py')
        execute(work, 'hodge/test_fold_table.py')
        execute(work, 'hodge/test_fold_report.py')
        execute(work, 'hodge/test_block_pair.py')
        execute(work, 'hodge/test_block_score.py')
        execute(work, 'hodge/test_circle_field.py')
        execute(work, 'hodge/test_circle_gain.py')
        execute(work, 'hodge/test_circle_score.py')
        execute(work, 'hodge/test_circle_table.py')
        execute(work, 'hodge/circle_score.py', report='hodge/circle.txt')
        execute(work, 'hodge/circle_verify.py')
        execute(work, 'hodge/test_circle_report.py')
        execute(work, 'hodge/test_projection.py')
        execute(work, 'hodge/trace.py', report='hodge/scores.txt')
        execute(work, 'hodge/report.py')
        execute(work, 'hodge/figure.py', report='hodge/spatial.svg')
        execute(work, 'hodge/test_article.py')
        execute(work, 'hodge/normal_bound.py', report='hodge/normal_bound.txt')
        execute(work, 'hodge/certificate.py')
        execute(work, 'hodge/test_normal_bound.py')
        execute(work, 'hodge/test_local_loop.py')
        execute(work, 'hodge/test_strip_record.py')
        execute(work, 'hodge/test_strip_score.py')
        execute(work, 'hodge/strip_score.py', report='hodge/strip.txt')
        execute(work, 'hodge/strip_table.py')
        execute(work, 'hodge/strip_figure.py', report='hodge/strip.svg')
        execute(work, 'hodge/test_strip_report.py')
        execute(work, 'hodge/test_seek.py')
        execute(work, 'hodge/test_seek_verify.py')
        execute(work, 'hodge/test_seek_report.py')
        execute(work, 'hodge/seek_figure.py', report='hodge/seek.svg')
        execute(work, 'hodge/test_profile.py')
        execute(work, 'hodge/profile.py', report='hodge/profile.txt')
        execute(work, 'hodge/test_offsets.py')
        execute(work, 'hodge/offsets.py', report='hodge/offsets.txt')
        execute(work, 'hodge/offset_figure.py', report='hodge/offsets.svg')
        execute(work, 'hodge/test_offset_report.py')
        execute(work, 'hodge/test_rank.py')
        execute(work, 'hodge/rank.py', report='hodge/rank.txt')
        execute(work, 'hodge/audit_rank.py')
        execute(work, 'hodge/test_rank_text.py')
        execute(work, 'hodge/test_swap.py')
        execute(work, 'hodge/swap.py', report='hodge/swap.txt')
        execute(work, 'hodge/audit_swap.py')
        execute(work, 'hodge/swap_figure.py', report='hodge/swaps.svg')
        execute(work, 'hodge/test_swap_text.py')
        execute(work, 'hodge/test_reencode.py')
        execute(work, 'hodge/reencode.py', report='hodge/reencode.txt')
        execute(work, 'hodge/audit_reencode.py')
        execute(work, 'hodge/test_reencode_text.py')
        execute(work, 'texture/offset_figure.py', report='texture/offsets.svg')
        execute(work, 'texture/test_offset_report.py')
        execute(work, 'texture/test_ranges.py')
        execute(work, 'texture/test_averaging.py')
        execute(work, 'texture/test_text.py')
        execute(work, 'observability/test_sampling.py')
        execute(work, 'observability/cone.py', report='observability/cone.txt')
        execute(work, 'observability/test_cone.py')
        execute(work, 'observability/road_bounds.py')
        execute(work, 'observability/test_footprint_lp.py')
        execute(work, 'observability/footprint_figure.py', report='observability/footprint.svg')
        execute(work, 'observability/angular.py', report='observability/angular.txt')
        execute(work, 'observability/test_angular.py')
        execute(work, 'observability/angular_figure.py', report='observability/angular.svg')
        execute(work, 'observability/test_clock_band.py')
        execute(work, 'observability/test_exposure_rate.py')
        execute(work, 'observability/finse.py')
        execute(work, 'observability/tarfala.py')
        execute(work, 'observability/test_order.py')
        execute(work, 'observability/test_band.py')
        execute(work, 'observability/shared.py', report='observability/shared.txt')
        execute(work, 'calibration/test_calibrate.py', report='calibration/results.txt')
        execute(work, 'calibration/clipping.py', report='calibration/clipping.txt')
        execute(work, 'availability/stopping.py', report='availability/stopping.txt')
        execute(work, 'ray/check_ray.py', report='ray/results.txt')
        execute(work, 'intervention/test_pair.py', report='intervention/results.txt')
        execute(work, 'footprint/replay.py', report='footprint/results.txt')
        execute(work, 'contact/compare.py', report='contact/results.txt')
        execute(work, 'contact/figure.py', report='contact/support.svg')
        execute(work, 'contact/test_witness.py', report='contact/witness.txt')
        execute(work, 'contact/test_resolution.py')
        execute(work, 'contact/test_status_sets.py')
        execute(work, 'contact/test_rounded_archive.py')
        execute(work, 'contact/rounded.py', report='contact/rounded.txt')
        execute(work, 'contact/audit_rounded.py')
        execute(work, 'contact/test_resolution_report.py')
        execute(work, 'contact/test_between.py')
        execute(work, 'contact/test_class_risk.py')
        execute(work, 'contact/test_zone_box.py')
        execute(work, 'contact/test_zones.py')
        execute(work, 'contact/zones.py', report='contact/zones.txt')
        execute(work, 'contact/test_zone_table.py')
        execute(work, 'contact/test_appearance.py')
        execute(work, 'contact/test_roughness_bound.py')
        execute(work, 'contact/appearance.py', report='contact/appearance.txt')
        execute(work, 'contact/check_appearance.py')
        execute(work, 'contact/test_appearance_report.py')
        execute(work, 'contact/test_shared_depth.py')
        execute(work, 'contact/test_probe_count.py')
        execute(work, 'contact/test_position_bounds.py')
        execute(work, 'contact/test_position_reversal.py')
        execute(work, 'contact/position.py', report='contact/position.txt')
        execute(work, 'contact/check_position.py')
        execute(work, 'contact/plot_position.py', report='contact/position.svg')
        execute(work, 'contact/test_position_report.py')
        execute(work, 'contact/test_position_risk.py')
        execute(work, 'contact/check_risk_material.py')
        execute(work, 'contact/risk_report.py', report='contact/risk.txt')
        execute(work, 'contact/verify_risk.py')
        execute(work, 'contact/test_risk_report.py')
        execute(work, 'contact/test_risk_slope.py')
        execute(work, 'contact/test_slope_report.py')
        execute(work, 'contact/slope_report.py', report='contact/slope.txt')
        execute(work, 'contact/verify_slope.py')
        execute(work, 'contact/test_slope_text.py')
        execute(work, 'contact/test_endpoint_cover.py')
        execute(work, 'contact/cover_report.py', report='contact/cover.txt')
        execute(work, 'contact/verify_cover.py')
        execute(work, 'contact/test_cover_text.py')
        execute(work, 'contact/test_last_interval.py')
        execute(work, 'contact/test_admissible.py')
        # verify_admissible repeats the model and checks the stored reports
        # against independent optimization, allowing nonunique history choices.
        execute(work, 'contact/verify_admissible.py')
        execute(work, 'contact/admissible_summary.py', report='contact/admissible_summary.txt')
        execute(work, 'contact/plot_admissible.py', report='contact/admissible.svg')
        execute(work, 'contact/test_admissible_report.py')
        execute(work, 'contact/test_enclose.py')
        execute(work, 'contact/test_continuation.py')
        execute(work, 'contact/continuation.py', report='contact/continuation.txt')
        execute(work, 'contact/verify_continuation.py')
        execute(work, 'contact/continuation_summary.py', report='contact/continuation_summary.txt')
        execute(work, 'contact/test_continuation_report.py')
        execute(work, 'contact/test_continuation_text.py')
        execute(work, 'contact/test_transfer_bound.py')
        execute(work, 'contact/test_transfer_geometry.py')
        # Regenerate fitted bounds, allowing numerical differences in the
        # table fit while requiring the same decisions and certificates.
        execute(work, 'contact/verify_transfer.py')
        execute(work, 'contact/test_transfer_report.py')
        execute(work, 'contact/transfer_summary.py', report='contact/transfer_summary.txt')
        execute(work, 'contact/plot_transfer.py', report='contact/transfer.svg')
        execute(work, 'contact/test_transfer_text.py')
        execute(work, 'contact/test_recovery_scope.py')
        execute(work, 'contact/common_loss.py', report='contact/common_loss.txt')
        execute(work, 'contact/check_common_loss.py')
        execute(work, 'contact/test_common_report.py')
        execute(work, 'contact/plot_common.py', report='contact/common.svg')
        execute(work, 'contact/test_plot_common.py')
        execute(work, 'contact/test_class_oracle.py')
        execute(work, 'contact/return_loss.py', report='contact/return_loss.txt')
        execute(work, 'contact/check_loss.py')
        execute(work, 'contact/return_figure.py', report='contact/return.svg')
        execute(work, 'contact/test_gaps.py', report='contact/gaps.txt')
        execute(work, 'contact/test_offset.py', report='contact/offset.txt')
        execute(work, 'contact/test_slopes.py', report='contact/slopes.txt')
        execute(work, 'contact/test_paired.py', report='contact/paired.txt')
        execute(work, 'contact/track.py', report='contact/track.txt')
        execute(work, 'contact/wheel_scan.py', report='contact/wheel_scan.txt')
        execute(work, 'contact/test_wheel_scan.py')
        execute(work, 'transport/test_sheet.py')
        execute(work, 'transport/sheet.py', report='transport/sheet.txt')
        execute(work, 'transport/offsets.py', report='transport/offsets.txt')
        execute(work, 'transport/view.py', report='transport/site.svg')
        execute(work, 'transport/precision.py')
        execute(work, 'transport/test_report.py')
        execute(work, 'contact/lag.py', report='contact/lag.txt')
        execute(work, 'contact/test_lag.py')
        execute(work, 'contact/test_timing.py', report='contact/timing.txt')
        execute(work, 'contact/test_missing.py', report='contact/missing.txt')
        execute(work, 'acquisition/study.py', report='acquisition/results.txt')
        execute(work, 'acquisition/verify.py')
        execute(work, 'acquisition/test_shutter.py')
        execute(work, 'acquisition/angular.py')
        execute(work, 'acquisition/test_angular.py')
        execute(work, 'acquisition/test_angular_text.py')
        execute(work, 'acquisition/test_phase.py')
        execute(work, 'acquisition/phase_figure.py', report='acquisition/phase.svg')
        execute(work, 'acquisition/test_phase_text.py')
        execute(work, 'acquisition/test_raw_reference.py')
        execute(work, 'acquisition/test_finite.py')
        execute(work, 'acquisition/finite.py', report='acquisition/finite.txt')
        execute(work, 'acquisition/shutter_figure.py', report='acquisition/shutter.svg')
        execute(work, 'acquisition/test_trailing.py')
        execute(work, 'acquisition/trailing.py', report='acquisition/trailing.txt')
        execute(work, 'acquisition/report_trailing.py')
        execute(work, 'acquisition/test_window_scores.py')
        execute(work, 'acquisition/test_window_check.py')
        execute(work, 'acquisition/test_window_report.py')
        execute(work, 'acquisition/window_grid.py', report='acquisition/window.txt')
        execute(work, 'acquisition/window_report.py')
        execute(work, 'acquisition/window_figure.py', report='acquisition/window.svg')
        execute(work, 'acquisition/speed.py', report='acquisition/speed.txt')
        execute(work, 'acquisition/spatial.py', report='acquisition/spatial.txt')
        execute(work, 'acquisition/inverse.py', report='acquisition/inverse.txt')
        execute(work, 'interaction/carryover.py', report='interaction/carryover.txt')
        execute(work, 'interaction/balance.py', report='interaction/balance.txt')
        execute(work, 'interaction/derived.py', report='interaction/derived.txt')
        execute(work, 'interaction/pairing.py', report='interaction/pairing.txt')
        execute(work, 'restart/check.py', report='restart/results.txt')
        execute(work, 'restart/audit.py')
        execute(work, 'surveys/check.py', report='surveys/results.txt')
        execute(work, 'drying/test_screen.py', report='drying/results.txt')
        execute(work, 'drying/test_clocks.py')
        execute(work, 'staf/directory.py')
        execute(work, 'staf/light_check.py')
        execute(work, 'staf/shared_site.py')
        execute(work, 'staf/active.py')
        execute(work, 'staf/test_two_visits.py')
        execute(work, 'staf/test_three_visits.py')
        execute(work, 'staf/visit_figure.py', report='staf/visits.svg')
        execute(work, 'staf/site_identity.py')
        execute(work, 'staf/test_site_quartic.py')
        execute(work, 'staf/site_replay.py')
        execute(work, 'staf/test_site_text.py')
        execute(work, 'sensitivity/measure.py', report='sensitivity/results.txt')
        execute(work, 'sensitivity/audit.py')
        execute(work, 'sensitivity/transfer.py', report='sensitivity/transfer.txt')
        execute(work, 'sensitivity/omit.py', report='sensitivity/omit.txt')
        execute(work, 'sensitivity/identity.py', report='sensitivity/identity.txt')
        execute(work, 'motion/turn.py', report='motion/results.txt')
        execute(work, 'motion/audit.py')
        execute(work, 'motion/test_returns.py')
        execute(work, 'motion/test_frame.py')
        execute(work, 'motion/returns.py', report='motion/returns.txt')
        execute(work, 'motion/figure.py', report='motion/drift.svg')
        execute(work, 'support/compare.py', report='support/results.txt')
        execute(work, 'flash/offline.py', report='flash/results.txt')
        execute(work, 'flash/test_interpolation.py')
        execute(work, 'flash/test_highlight.py')
        execute(work, 'highlights/study.py', report='highlights/results.txt')
        execute(work, 'relighting/study.py', report='relighting/results.txt')
        execute(work, 'relighting/verify.py')
        execute(work, 'display/study.py', report='display/results.txt')
        execute(work, 'display/verify.py')
        execute(work, 'display/reverse.py')
        execute(work, 'display/test_balanced.py')
        execute(work, 'display/balanced.py', report='display/balanced.txt')
        execute(work, 'display/audit_balanced.py')
        execute(work, 'display/test_mixtures.py')
        execute(work, 'display/mixtures.py', report='display/mixtures.txt')
        execute(work, 'display/audit_mixtures.py')
        execute(work, 'display/test_sharing.py')
        execute(work, 'display/sharing.py', report='display/sharing.txt')
        execute(work, 'display/audit_sharing.py')
        execute(work, 'sampling/test_law.py')
        execute(work, 'sampling/evaluate.py', report='sampling/results.txt')
        execute(work, 'sampling/verify.py')
        execute(work, 'moments/witness.py')
        execute(work, 'traffic/test_support.py')
        execute(work, 'return-grid/test_centre.py')
        execute(work, 'return-grid/test_score.py')
        execute(work, 'return-grid/predict.py', report='return-grid/predictions.txt')
        execute(work, 'return-grid/check_grid.py', '--predictions-only')
        execute(work, 'return-grid/score.py', report='return-grid/scores.txt')
        execute(work, 'return-grid/check_grid.py')
        execute(work, 'return-grid/figure.py', report='return-grid/ranges.svg')
        execute(work, 'trampling/test_visits.py')
        execute(work, 'trampling/visits.py', report='trampling/visits.txt')
        execute(work, 'trampling/test_patch.py')
        execute(work, 'trampling/patch.py', report='trampling/patch.txt')
        execute(work, 'trampling/patch_figure.py', report='trampling/patch.svg')
        execute(work, 'trampling/test_calibration.py')
        execute(work, 'trampling/test_return.py')
        execute(work, 'spill/test_storage.py')
        execute(work, 'spill/test_transfer.py')
        execute(work, 'spill/test_queries.py')
        execute(work, 'spill/figure.py', report='spill/transfer.svg')
        execute(work, 'spill/test_shore.py')
        execute(work, 'spill/report_shore.py', report='spill/shore.txt')
        execute(work, 'spill/audit_shore.py')
        execute(work, 'spill/test_shore_report.py')
        execute(work, 'spill/test_lemma.py')
        execute(work, 'spill/test_clock.py')
        execute(work, 'spill/report_gate.py', report='spill/gate.txt')
        execute(work, 'spill/audit_gate.py')
        execute(work, 'spill/test_gate_report.py')
        execute(work, 'spill/gate_figure.py', report='spill/gate.svg')
        execute(work, 'spill/test_datum.py')
        execute(work, 'spill/datum_groups.py')
        execute(work, 'spill/datum.py', report='spill/datum.txt')
        execute(work, 'spill/audit_datum.py')
        execute(work, 'spill/test_datum_report.py')
        execute(work, 'spill/test_robust_site.py')
        execute(work, 'spill/check_pointwise.py')
        execute(work, 'spill/test_clock_bound.py')
        execute(work, 'spill/audit_clock_fit.py')
        execute(work, 'spill/clock_figure.py', report='spill/clock.svg')
        execute(work, 'spill/test_paths.py')
        execute(work, 'spill/test_reachable_clock.py')
        execute(work, 'spill/test_chains.py')
        execute(work, 'spill/test_response_audit.py')
        execute(work, 'spill/report_response.py', report='spill/response.txt')
        execute(work, 'spill/audit_response.py')
        execute(work, 'spill/test_response_text.py')
        execute(work, 'spill/test_chord.py')
        execute(work, 'spill/report_chord.py', report='spill/chord.txt')
        execute(work, 'spill/audit_chord.py')
        execute(work, 'spill/test_chord_text.py')
        execute(work, 'spill/chord_figure.py', report='spill/chord.svg')
        execute(work, 'spill/test_ranking.py')
        execute(work, 'spill/ranking_check.py')
        execute(work, 'spill/test_ranking_report.py')
        execute(work, 'spill/report_ranking.py', report='spill/ranking.txt')
        execute(work, 'spill/audit_ranking.py')
        execute(work, 'spill/test_ranking_text.py')
        execute(work, 'spill/ranking_figure.py', report='spill/ranking.svg')
        execute(work, 'spill/test_triangle.py')
        execute(work, 'spill/test_hinge.py')
        execute(work, 'spill/test_hinge_report.py')
        execute(work, 'spill/report_hinge.py', report='spill/hinge.txt')
        execute(work, 'spill/audit_hinge.py')
        execute(work, 'spill/test_hinge_text.py')
        execute(work, 'spill/audit_smoothing.py')
        execute(work, 'spill/hinge_figure.py', report='spill/hinge.svg')
        execute(work, 'spill/test_hinge_summary.py')
        execute(work, 'spill/test_concavity.py')
        execute(work, 'spill/test_three_drops.py')
        execute(work, 'spill/drops_figure.py', report='spill/drops.svg')
        execute(work, 'spill/test_three_text.py')
        execute(work, 'spill/test_concavity_score.py')
        execute(work, 'spill/test_concavity_table.py')
        execute(work, 'spill/concavity_score.py', report='spill/concavity.txt')
        execute(work, 'spill/test_concavity_face.py')
        execute(work, 'spill/test_concavity_report.py')
        execute(work, 'trampling/test_readout.py')
        execute(work, 'trampling/report_readout.py', report='trampling/readout.txt')
        execute(work, 'trampling/check_readout.py')
        execute(work, 'snow-angle/test_order.py')
        execute(work, 'snow-code/test_curve.py')
        execute(work, 'snow-code/test_payload.py')
        execute(work, 'snow-code/test_study.py')
        execute(work, 'snow-code/test_elimination.py')
        execute(work, 'snow-code/test_checks.py')
        execute(work, 'snow-code/test_validation.py')
        execute(work, 'snow-code/test_table.py')
        execute(work, 'snow-code/test_results.py')
        execute(work, 'snow-code/test_lattice.py')
        execute(work, 'snow-code/test_lattice_dual.py')
        execute(work, 'snow-code/test_lattice_study.py')
        execute(work, 'snow-code/test_lattice_table.py')
        execute(work, 'snow-code/test_lattice_report.py')
        execute(work, 'snow-code/test_decode.py')
        execute(work, 'snow-angle/measure.py', report='snow-angle/counts.txt')
        execute(work, 'snow-angle/test_report.py')
        execute(work, 'angular-shape/test_shape.py')
        execute(work, 'angular-shape/test_exact.py')
        execute(work, 'angular-shape/report.py', report='angular-shape/counts.txt')
        execute(work, 'angular-shape/test_report.py')
        execute(work, 'joint-shape/test_joint.py')
        execute(work, 'joint-shape/measure_joint.py', report='joint-shape/counts.txt')
        execute(work, 'joint-shape/test_results.py')
        execute(work, 'cross-view/test_bound.py')
        execute(work, 'cross-view/measure_pairs.py', report='cross-view/counts.txt')
        execute(work, 'cross-view/test_pairs.py')
        execute(work, 'receiver/test_study.py')
        execute(work, 'receiver/study.py', report='receiver/results.txt')
        execute(work, 'receiver/check_results.py')
        execute(work, 'normal-tilt/test_tilt.py')
        execute(work, 'normal-tilt/report_tilt.py', report='normal-tilt/results.txt')
        execute(work, 'normal-tilt/audit_tilt.py')
        execute(work, 'aperture-balance/test_symmetry.py')
        execute(work, 'centroid/test_moment.py')
        execute(work, 'centroid/measure.py', report='centroid/results.txt')
        execute(work, 'centroid/audit.py')
        execute(work, 'centroid/test_claims.py')
        execute(work, 'aperture-balance/measure.py', report='aperture-balance/results.txt')
        execute(work, 'aperture-balance/audit.py')
        execute(work, 'receiver/test_smith.py')
        execute(work, 'aperture-balance/figure.py', report='aperture-balance/sensitivity.svg')
        execute(work, 'site-link/records.py')
        execute(work, 'site-link/measure.py', report='site-link/results.txt')
        execute(work, 'site-link/audit.py')
        execute(work, 'site-link/test_tables.py')
        execute(work, 'shift/test_geometry.py')
        execute(work, 'shared-shift/test_area.py')
        execute(work, 'shift/measure.py', report='shift/results.txt')
        execute(work, 'shift/audit.py')
        execute(work, 'shift/figure.py', report='shift/limits.svg')
        execute(work, 'shift/test_report.py')
        execute(work, 'shift/test_precision.py')
        execute(work, 'shift/precision.py', report='shift/precision.txt')
        execute(work, 'shift/test_precision_report.py')
        execute(work, 'shared-shift/test_corners.py')
        execute(work, 'shared-shift/test_readout.py')
        execute(work, 'shared-shift/test_study.py')
        execute(work, 'registration-law/test_law.py')
        execute(work, 'registration-law/test_fields.py')
        execute(work, 'registration-law/test_risk.py')
        execute(work, 'shared-shift/test_figure.py')
        execute(work, 'shared-shift/test_verify.py')
        execute(work, 'shared-shift/study.py', report='shared-shift/results.txt')
        execute(work, 'shared-shift/verify.py')
        execute(work, 'shared-shift/figure.py', report='shared-shift/alignment.svg')
        execute(work, 'shared-shift/detail.py', report='shared-shift/detail.svg')
        execute(work, 'shared-shift/test_report.py')
        execute(work, 'registration-law/test_calibrate.py')
        execute(work, 'registration-law/calibrate.py', report='registration-law/results.txt')
        execute(work, 'registration-law/check_laws.py')
        execute(work, 'registration-law/figure.py', report='registration-law/dependence.svg')
        execute(work, 'registration-law/test_quadrature.py')
        execute(work, 'registration-law/test_expected.py')
        execute(work, 'registration-law/expected.py', report='registration-law/expected.txt')
        execute(work, 'area-average/test_isolate.py')
        execute(work, 'area-average/test_average.py')
        execute(work, 'area-average/average.py', report='area-average/results.txt')
        execute(work, 'area-average/check_report.py')
        execute(work, 'area-average/figure.py', report='area-average/width.svg')
        execute(work, 'area-average/test_strips.py')
        execute(work, 'area-average/test_widths.py')
        execute(work, 'area-average/widths.py', report='area-average/widths.txt')
        execute(work, 'area-average/audit_widths.py')
        execute(work, 'area-average/test_signal_controls.py')
        execute(work, 'area-average/test_lit.py')
        execute(work, 'area-average/lit.py', report='area-average/lit.txt')
        execute(work, 'area-average/verify_lit.py')
        execute(work, 'area-average/test_lit_report.py')
        execute(work, 'area-average/lit_figure.py', report='area-average/lit.svg')
        execute(work, 'area-average/test_storm.py')
        execute(work, 'area-average/storm.py', report='area-average/storm.txt')
        execute(work, 'area-average/verify_storm.py')
        execute(work, 'area-average/test_storm_report.py')
        execute(work, 'area-average/test_faces.py')
        execute(work, 'area-average/test_determinant.py')
        execute(work, 'area-average/test_joint.py')
        execute(work, 'area-average/joint.py', report='area-average/joint.txt')
        execute(work, 'area-average/verify_joint.py')
        execute(work, 'area-average/verify_midpoint.py')
        execute(work, 'area-average/test_light_claims.py')
        execute(work, 'registration-law/check_expected.py')
        execute(work, 'registration-law/risk_figure.py', report='registration-law/means.svg')
        execute(work, 'traffic/test_measure.py')
        execute(work, 'traffic/measure.py', report='traffic/results.txt')
        execute(work, 'traffic/verify.py')
        execute(work, 'traffic-spectrum/bounds.py', report='traffic-spectrum/results.txt')
        execute(work, 'traffic-spectrum/verify.py')
        execute(work, 'traffic-spectrum/test_report.py')
        execute(work, 'traffic-spectrum/figure.py', report='traffic-spectrum/visits.svg')
        execute(work, 'traffic-spectrum/test_figure.py')
        execute(work, 'dune/test_directory.py')
        execute(work, 'dune/test_strip.py')
        execute(work, 'dune/test_empty.py')
        execute(work, 'dune/test_amended.py')
        execute(work, 'dune/test_summary.py')
        execute(work, 'dune/test_support.py')
        execute(work, 'dune/recount.py', report='dune/recount.txt')
        execute(work, 'dune/summary.py', report='dune/results.txt')
        execute(work, 'pass-direction/test_offset.py')
        execute(work, 'pass-direction/test_report.py')
        execute(work, 'pass-direction/study.py', report='pass-direction/results.txt')
        execute(work, 'pass-direction/check_results.py')
        execute(work, 'pass-direction/figure.py', report='pass-direction/offset.svg')
        execute(work, 'traffic/figure.py', report='traffic/volumes.svg')
        execute(work, 'moments/test_kernel.py')
        execute(work, 'moments/measure.py', report='moments/results.txt')
        execute(work, 'moments/verify_moments.py')
        execute(work, 'moments/figure.py', report='moments/risk.svg')
        execute(work, 'interaction/contrast.py', report='interaction/results.txt')
        execute(work, 'memory/bound.py', report='memory/results.txt')
        execute(work, 'memory/audit.py')
        execute(work, 'memory/separate.py', report='memory/separation.txt')
        execute(work, 'memory/test_stable.py')
        execute(work, 'memory/test_stable_score.py')
        execute(work, 'memory/test_stable_material.py')
        execute(work, 'memory/stable_score.py', report='memory/stable.txt')
        execute(work, 'memory/stable_material.py', report='memory/stable_material.txt')
        execute(work, 'memory/stable_verify.py')
        execute(work, 'memory/test_stable_verify.py')
        execute(work, 'memory/test_stable_table.py')
        execute(work, 'memory/test_stable_report.py')
        execute(work, 'memory/test_changes.py')
        execute(work, 'memory/changes_score.py', report='memory/changes.txt')
        execute(work, 'memory/test_changes_table.py')
        execute(work, 'memory/test_changes_report.py')
        execute(work, 'forecast/study.py', report='forecast/results.txt')
        execute(work, 'forecast/audit.py')
        execute(work, 'forecast/signs.py', report='forecast/signs.txt')
        execute(work, 'forecast/figure.py', report='forecast/forecast.svg')
        execute(work, 'chronology/study_controls.py', report='chronology/results.txt')
        execute(work, 'flag-reliability/test_curves.py')
        execute(work, 'flag-reliability/test_spatial.py')
        execute(work, 'flag-reliability/test_report.py')
        execute(work, 'flag-reliability/reliability.py', report='flag-reliability/results.txt')
        execute(work, 'flag-reliability/check_curves.py')
        execute(work, 'flag-reliability/figure.py', report='flag-reliability/thresholds.svg')
        execute(work, 'flag-reliability/test_surface.py')
        execute(work, 'flag-reliability/surface.py', report='flag-reliability/spatial.txt')
        execute(work, 'flag-reliability/check_surface.py')
        execute(work, 'chronology/weights.py', report='chronology/weights.txt')
        execute(work, 'availability/test_evidence.py', report='availability/results.txt')
        execute(work, 'availability/smoothing.py')
        execute(work, 'availability/capillary.py')
        execute(work, 'availability/boundary.py', report='availability/boundary.txt')
        execute(work, 'availability/assignment.py', report='availability/assignment.txt')
        execute(work, 'split/test_audit.py')
        execute(work, 'split/audit.py', report='split/counts.txt')
        execute(work, 'split/figure.py', report='split/design.svg')
        execute(work, 'split/resolution.py', report='split/resolution.txt')
        execute(work, 'split/test_report.py')
        execute(work, 'split/test_inventory.py')
        execute(work, 'split/inventory.py', report='split/inventory.txt')
        execute(work, 'availability/assignment_figure.py', report='availability/assignment.svg')
        execute(work, 'availability/crossing.py', report='availability/crossing.txt')
        execute(work, 'availability/variance.py', report='availability/variance.txt')
        execute(work, 'cancellation/measure.py', report='cancellation/results.txt')
        execute(work, 'cancellation/figure.py', report='cancellation/normal.svg')
        execute(work, 'article/check.py')
        execute(work, 'article/test_check.py')
        execute(work, 'article/test_appendices.py')
        execute(work, 'article/test_observations.py')
        execute(work, 'article/test_revisit.py')
        execute(work, 'article/test_summaries.py')
        execute(work, 'article/test_decisions.py')
        execute(work, 'article/response_figure.py', report='article/response.svg')
        execute(work, 'article/test_response_figure.py')
        execute(work, 'article/test_units.py')
        execute(work, 'article/test_evidence_guide.py')
        execute(work, 'hodge/test_storage_layout.py')
        execute(work, 'article/test_action.py')
        execute(work, 'article/test_schedule.py')
        execute(work, 'article/schedule.py', report='article/schedule.txt')
        execute(work, 'article/test_schedule_text.py')
        execute(work, 'article/test_traces.py')
        execute(work, 'article/test_memory.py')
    print('All CPU checks passed.')


if __name__ == '__main__':
    main()
