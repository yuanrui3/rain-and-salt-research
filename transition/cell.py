"""Vectorized ice-cell simulation for the public experiments.

State columns are signed heat (mm ice equivalent) and rime in [0,1].
The simplified heat budget is a synthetic test problem for order and time
subdivision. It has no calibration for ice safety or natural water bodies.
"""
import numpy as np


def smooth(x):
    t = np.clip(x, 0., 1.)
    return t*t*(3.-2.*t)


def rates(events):
    """Compute forcing a, sensible heat coefficient b, deposition and relaxation."""
    offshore, fetch, _, air, water, sun, clouds, wind, rain, rh, frost = events.T
    sun = np.maximum(0., sun)
    clouds = np.clip(clouds, 0., 1.)
    dark = 1.-smooth(6.*sun)
    flow = np.maximum(wind, 0.) * (1.-.88*(1.-fetch)*(1.-offshore))
    liquid = np.maximum(rain, 0.) * smooth((air+1.)/2.)
    transfer = 11.+.34*flow+1.16*liquid
    mix = .57+2.15*offshore+.34*flow+.9*liquid
    radiation = 224.*sun*(1.-.72*clouds)-20.*dark*(1.-.84*clouds)
    heat_capacity = (4186./306.)*(.025+.255*offshore**2)
    a = (radiation + transfer*air + mix*np.maximum(water, 0.)) * (3.6/306.)
    b = (transfer+mix)*(3.6/306.)/heat_capacity
    deposit = np.clip(np.clip(rh/100., 0., 1.)*dark*smooth(-air/3.)
                      +.4*(rain-liquid)+frost, 0., 1.)
    relaxation = .23+.8*sun+.22*liquid+.12*np.maximum(air,0.)
    return a, b, deposit, relaxation


def _continuous(z, hours, a, b, deposit, rate):
    """Exact solution of H' = a - b max(H,0) over one constant event."""
    heat, rime = z.T
    end = np.empty_like(z)
    frozen = heat < 0
    # Ice persists, or melts and the remaining time heats liquid water.
    tentative = heat + a*hours
    stays = frozen & (tentative < 0)
    end[stays,0] = tentative[stays]
    melt = frozen & ~stays
    after = hours[melt] + heat[melt]/a[melt]
    end[melt,0] = -a[melt]/b[melt]*np.expm1(-b[melt]*after)

    # Initially liquid. Integrate up to freezing only when the forcing is negative.
    time_to_ice = np.full_like(heat, np.inf)
    cooling = ~frozen & (a < 0)
    time_to_ice[cooling] = np.log1p(-b[cooling]*heat[cooling]/a[cooling])/b[cooling]
    forms = (hours >= time_to_ice)
    liquid = ~frozen & ~forms
    end[forms,0] = a[forms]*(hours[forms]-time_to_ice[forms])
    factor = -np.expm1(-b[liquid]*hours[liquid])
    end[liquid,0] = heat[liquid]*(1.-factor) + a[liquid]/b[liquid]*factor

    # Fresh ice starts clean. Dissolved ice cannot carry rime.
    on_ice = np.where(stays, hours, np.maximum(0., hours-time_to_ice))
    start = np.where(stays, rime, 0.)
    end[:,1] = start + (deposit-start)*(-np.expm1(-rate*on_ice))
    return end


def advance(state, events, seconds):
    """Advance each row independently. A zero step selects continuous replay.

    Event fields are offshore, fetch, duration in seconds, air and water in
    Celsius, solar elevation proxy, cloud fraction, wind, precipitation,
    relative humidity in percent and a frost input.
    """
    z = np.asarray(state, dtype=float)
    e = np.asarray(events, dtype=float)
    if z.ndim != 2 or z.shape[1] != 2 or e.shape != (len(z), 11):
        raise ValueError("Expected state (N,2) and forcing (N,11)")
    if not np.isfinite(z).all() or not np.isfinite(e).all() or not np.isfinite(seconds):
        raise ValueError("Non-finite input")
    duration = e[:,2]
    if seconds < 0 or (duration < 0).any():
        raise ValueError("Negative time")
    a, b, deposit, rate = rates(e)
    if seconds == 0:
        out = _continuous(z, duration/3600., a, b, deposit, rate)
    else:
        h, r = z.T
        for offset in np.arange(0., duration.max(initial=0.), seconds):
            dt = np.clip(duration-offset, 0., seconds)/3600.
            energy = h + a*dt
            h = np.where(energy > 0., energy/(1.+b*dt), energy)
            r = np.where(h < 0., r+(deposit-r)*np.minimum(rate*dt,1.), 0.)
        out = np.column_stack([h,r])
    out[duration==0.] = z[duration==0.]
    if not np.isfinite(out).all():
        raise ArithmeticError("Numerical failure")
    return out
