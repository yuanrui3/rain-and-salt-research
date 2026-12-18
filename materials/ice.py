"""Synthetic test material. Outputs tangent-space normals and roughness only."""
from pathlib import Path

import numpy as np

WEIGHTS = Path(__file__).with_name("calibration.npz")
WAVES = np.array([[3.1, 1.7], [-1.9, 5.7], [7.9, -2.3], [6.4, 8.2]])
DIRECTIONS = WAVES / np.linalg.norm(WAVES, axis=1, keepdims=True)


def load_model():
    """Return plain arrays from the locally trained calibration model."""
    with np.load(WEIGHTS, allow_pickle=False) as stored:
        return {k: stored[k] for k in stored.files}


def _features(uv, frost, instance):
    # Fixed phase for a surface, independent of view, sampling order and time.
    phase = np.random.default_rng(instance).uniform(0, 2*np.pi, size=4)
    a = 2*np.pi * (uv @ WAVES.T) + phase
    return np.column_stack((np.sin(a), np.cos(a), 2*frost-1))


def _target(x):
    # Invented microscopic ridge and roughness signal. No physical calibration.
    s, c, state = x[:, :4], x[:, 4:8], x[:, 8:9]
    height = c @ np.array([[0.44], [-0.32], [0.18], [0.26]])
    ridge = np.tanh(3.2 * height + 0.9 * state)
    slope = (s * [0.44, -0.32, 0.18, 0.26]) @ DIRECTIONS
    slope *= 0.65 + 0.73 * (1-ridge**2)
    rough = 0.68 * ridge + 0.22 * c[:, 2:3] * s[:, :1]
    return np.hstack([slope, rough])


def _basis(x, quadratic):
    if not quadratic:
        return np.column_stack([x, np.ones(len(x))])
    i, j = np.triu_indices(x.shape[1])
    return np.column_stack([x, np.ones(len(x)), x[:, i] * x[:, j]])


def _mlp(x, net):
    h = np.tanh(x @ net["w1"] + net["b1"])
    g = np.tanh(h @ net["w2"] + net["b2"])
    return h, g, g @ net["w3"] + net["b3"]


def _unit(x, size, name):
    arr = np.broadcast_to(np.asarray(x, dtype=float), (size,))
    if not np.all(np.isfinite(arr) & (arr >= 0) & (arr <= 1)):
        raise ValueError(f"{name} must be finite and in [0, 1]")
    return arr


def evaluate(uv, frost, instance, mask, model=None, mode="neural"):
    """Evaluate N surface coordinates. Return [nx,ny,nz,roughness] per row.

    frost and mask must each be scalar or shape (N,), between zero and one.
    instance is a nonnegative integer detail seed. The caller supplies the
    support mask. By design this API cannot infer its shape or move geometry.
    """
    uv = np.asarray(uv, dtype=float)
    if uv.ndim != 2 or uv.shape[1] != 2 or not np.all(np.isfinite(uv)):
        raise ValueError("uv must be a finite (N, 2) array")
    if not isinstance(instance, (int, np.integer)) or instance < 0:
        raise ValueError("instance must be a nonnegative integer")
    f = _unit(frost, len(uv), "frost")
    gate = f * _unit(mask, len(uv), "mask")
    if mode == "base":
        correction = np.zeros((len(uv), 3))
    else:
        x = _features(uv, f, int(instance))
        if mode == "reference":
            correction = _target(x)
        else:
            model = load_model() if model is None else model
            if mode in ("procedural", "linear"):
                correction = _basis(x, mode == "procedural") @ model[mode]
            elif mode in ("neural", "frozen"):
                if mode == "frozen":
                    x[:, -1] = 0.0  # fixed 0.5 internal state, true external envelope
                correction = _mlp(x, model)[-1]
            else:
                raise ValueError(f"unknown mode {mode}")
    residual = gate[:, None] * np.clip(correction, -1.5, 1.5)
    n = np.column_stack((0.14 * residual[:, :2], np.ones(len(uv))))
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    rough = np.clip(0.09 + 0.42 * gate + 0.16 * residual[:, 2], 0.04, 1.0)
    return np.column_stack((n, rough))
