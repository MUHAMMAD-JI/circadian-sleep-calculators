"""
circadian_formulas.py
=====================

Small, dependency-free reference implementations of common sleep and
circadian calculations:

* 90-minute sleep cycle bedtimes and wake times
* caffeine half-life (first-order exponential decay)
* sleep efficiency
* sleep debt

All clock times are handled as minutes since midnight with modular
arithmetic, so calculations that cross midnight work correctly.

These formulas use population averages (for example, ~90-minute cycles,
~15-minute sleep onset, ~5-hour caffeine half-life). They are educational
estimates, not medical advice.

Interactive versions of these tools: https://circadianiq.com/free-sleep-calculators/
Project homepage: https://circadianiq.com/

License: MIT
"""

from __future__ import annotations

import math
from typing import Iterable, Sequence

__version__ = "1.0.0"
__all__ = [
    "DAY_MINUTES",
    "normalize_minutes",
    "parse_time",
    "format_time",
    "bedtimes_for_wake",
    "wake_times_for_bedtime",
    "caffeine_remaining",
    "total_caffeine",
    "hours_until_caffeine_below",
    "sleep_efficiency",
    "sleep_debt",
]

DAY_MINUTES = 24 * 60


# ---------------------------------------------------------------------------
# Time helpers
# ---------------------------------------------------------------------------

def normalize_minutes(minutes: float) -> int:
    """Wrap any minute value into the range [0, 1440)."""
    return int(round(minutes)) % DAY_MINUTES


def parse_time(hhmm: str) -> int:
    """Convert ``"HH:MM"`` (24-hour) to minutes since midnight."""
    try:
        hours_s, mins_s = hhmm.strip().split(":")
        hours, mins = int(hours_s), int(mins_s)
    except ValueError as exc:
        raise ValueError(f"Expected time as 'HH:MM', got {hhmm!r}") from exc
    if not (0 <= hours < 24 and 0 <= mins < 60):
        raise ValueError(f"Time out of range: {hhmm!r}")
    return hours * 60 + mins


def format_time(minutes: float) -> str:
    """Convert minutes since midnight to ``"HH:MM"`` (24-hour)."""
    m = normalize_minutes(minutes)
    return f"{m // 60:02d}:{m % 60:02d}"


# ---------------------------------------------------------------------------
# 90-minute sleep cycles
# ---------------------------------------------------------------------------

def bedtimes_for_wake(
    wake_time: str,
    cycles: Sequence[int] = (6, 5, 4),
    cycle_minutes: int = 90,
    onset_minutes: int = 15,
) -> list[dict]:
    """Suggest bedtimes that end near a cycle boundary before ``wake_time``.

    bedtime = wake - onset_minutes - cycles * cycle_minutes
    """
    if cycle_minutes <= 0 or onset_minutes < 0:
        raise ValueError("cycle_minutes must be > 0 and onset_minutes >= 0")
    wake = parse_time(wake_time)
    out = []
    for n in cycles:
        if n <= 0:
            raise ValueError("cycles must be positive")
        bed = wake - onset_minutes - n * cycle_minutes
        out.append({
            "cycles": n,
            "sleep_hours": round(n * cycle_minutes / 60, 2),
            "bedtime": format_time(bed),
        })
    return out


def wake_times_for_bedtime(
    bedtime: str,
    cycles: Sequence[int] = (4, 5, 6),
    cycle_minutes: int = 90,
    onset_minutes: int = 15,
) -> list[dict]:
    """Suggest wake times that fall near a cycle boundary after ``bedtime``.

    wake = bedtime + onset_minutes + cycles * cycle_minutes
    """
    if cycle_minutes <= 0 or onset_minutes < 0:
        raise ValueError("cycle_minutes must be > 0 and onset_minutes >= 0")
    bed = parse_time(bedtime)
    out = []
    for n in cycles:
        if n <= 0:
            raise ValueError("cycles must be positive")
        wake = bed + onset_minutes + n * cycle_minutes
        out.append({
            "cycles": n,
            "sleep_hours": round(n * cycle_minutes / 60, 2),
            "wake_time": format_time(wake),
        })
    return out


# ---------------------------------------------------------------------------
# Caffeine half-life
# ---------------------------------------------------------------------------

def caffeine_remaining(dose_mg: float, hours_elapsed: float, half_life_hours: float = 5.0) -> float:
    """Remaining caffeine (mg) after ``hours_elapsed``.

    C(t) = C0 * (1/2) ** (t / half_life)
    """
    if dose_mg < 0 or hours_elapsed < 0:
        raise ValueError("dose_mg and hours_elapsed must be non-negative")
    if half_life_hours <= 0:
        raise ValueError("half_life_hours must be positive")
    return dose_mg * 0.5 ** (hours_elapsed / half_life_hours)


def total_caffeine(
    doses: Iterable[tuple[float, float]],
    at_hour: float,
    half_life_hours: float = 5.0,
) -> float:
    """Sum remaining caffeine from multiple doses at time ``at_hour``.

    ``doses`` is an iterable of ``(intake_hour, dose_mg)`` pairs on a
    continuous hour scale (for example, 14.5 = 14:30). Doses taken after
    ``at_hour`` are ignored.
    """
    total = 0.0
    for intake_hour, dose_mg in doses:
        if intake_hour <= at_hour:
            total += caffeine_remaining(dose_mg, at_hour - intake_hour, half_life_hours)
    return total


def hours_until_caffeine_below(
    dose_mg: float,
    threshold_mg: float,
    half_life_hours: float = 5.0,
) -> float:
    """Hours until a dose decays below ``threshold_mg``.

    t = half_life * log2(C0 / C_target)
    """
    if threshold_mg <= 0:
        raise ValueError("threshold_mg must be positive")
    if half_life_hours <= 0:
        raise ValueError("half_life_hours must be positive")
    if dose_mg <= threshold_mg:
        return 0.0
    return half_life_hours * math.log2(dose_mg / threshold_mg)


# ---------------------------------------------------------------------------
# Sleep efficiency and sleep debt
# ---------------------------------------------------------------------------

def sleep_efficiency(asleep_minutes: float, in_bed_minutes: float) -> float:
    """Sleep efficiency (%) = time asleep / time in bed * 100.

    Values around 85% or higher are commonly considered healthy for adults.
    """
    if in_bed_minutes <= 0:
        raise ValueError("in_bed_minutes must be positive")
    if asleep_minutes < 0:
        raise ValueError("asleep_minutes must be non-negative")
    if asleep_minutes > in_bed_minutes:
        raise ValueError("asleep_minutes cannot exceed in_bed_minutes")
    return round(asleep_minutes / in_bed_minutes * 100, 1)


def sleep_debt(
    daily_sleep_hours: Iterable[float],
    target_hours: float = 8.0,
    allow_surplus_offset: bool = False,
) -> float:
    """Accumulated sleep debt in hours over a sequence of days.

    By default only shortfalls count (extra sleep on one night does not
    cancel a deficit on another). Set ``allow_surplus_offset=True`` to let
    surplus sleep reduce the total.
    """
    if target_hours <= 0:
        raise ValueError("target_hours must be positive")
    debt = 0.0
    for hours in daily_sleep_hours:
        if hours < 0:
            raise ValueError("sleep hours must be non-negative")
        diff = target_hours - hours
        debt += diff if allow_surplus_offset else max(0.0, diff)
    return round(debt, 2)


if __name__ == "__main__":
    print("Bedtimes for 06:30 wake:", bedtimes_for_wake("06:30"))
    print("Wake times for 23:00 bedtime:", wake_times_for_bedtime("23:00"))
    print("200 mg caffeine after 10 h:", round(caffeine_remaining(200, 10), 1), "mg")
    print("Hours for 200 mg to fall below 50 mg:", round(hours_until_caffeine_below(200, 50), 2))
    print("Two coffees (08:00 95 mg, 14:00 95 mg) remaining at 23:00:",
          round(total_caffeine([(8, 95), (14, 95)], 23), 1), "mg")
    print("Sleep efficiency 420/480 min:", sleep_efficiency(420, 480), "%")
    print("Sleep debt [6.5, 7, 5.5, 8, 6] vs 8 h:", sleep_debt([6.5, 7, 5.5, 8, 6]), "h")
