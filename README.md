# Circadian Sleep Calculators

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](circadian_formulas.py)
[![JavaScript ES Module](https://img.shields.io/badge/javascript-ES%20module-f7df1e.svg)](circadian_formulas.js)
[![Dependencies: none](https://img.shields.io/badge/dependencies-none-brightgreen.svg)](#installation)
[![Interactive tools](https://img.shields.io/badge/interactive%20tools-circadianiq.com-6f42c1.svg)](https://circadianiq.com/free-sleep-calculators/)

Open-source, dependency-free reference implementations of common **sleep and circadian rhythm calculations** in Python and JavaScript:

- 90-minute sleep cycle bedtimes and wake times
- Caffeine half-life and exponential clearance
- Sleep efficiency
- Sleep debt

Interactive, no-signup versions of these calculators are available at **[CircadianIQ](https://circadianiq.com/)**.

> **Disclaimer:** These formulas use population averages and are intended for education and planning. They do not measure your actual sleep stages or caffeine levels and are not medical advice.

---

## Contents

- [Installation](#installation)
- [Quick start](#quick-start)
- [Formulas](#formulas)
  - [90-minute sleep cycles](#1-90-minute-sleep-cycles)
  - [Caffeine half-life](#2-caffeine-half-life)
  - [Sleep efficiency](#3-sleep-efficiency)
  - [Sleep debt](#4-sleep-debt)
- [API reference](#api-reference)
- [Interactive tools](#interactive-circadianiq-tools)
- [Background and references](#background-and-references)
- [License](#license)

## Installation

Clone the repository. No packages are required.

```bash
git clone https://github.com/MUHAMMAD-JI/circadian-sleep-calculators.git
cd circadian-sleep-calculators
python3 circadian_formulas.py   # runs the Python demo
```

Requirements: Python 3.9+ or any modern JavaScript runtime with ES module support (Node.js, Deno, browsers).

## Quick start

### Python

```python
from circadian_formulas import (
    bedtimes_for_wake,
    caffeine_remaining,
    sleep_efficiency,
    sleep_debt,
)

print(bedtimes_for_wake("06:30"))
# [{'cycles': 6, 'sleep_hours': 9.0, 'bedtime': '21:15'},
#  {'cycles': 5, 'sleep_hours': 7.5, 'bedtime': '22:45'},
#  {'cycles': 4, 'sleep_hours': 6.0, 'bedtime': '00:15'}]

print(round(caffeine_remaining(200, 10), 1))   # 50.0 mg
print(sleep_efficiency(420, 480))             # 87.5 %
print(sleep_debt([6.5, 7, 5.5, 8, 6]))        # 7.0 h
```

### JavaScript

```js
import {
  bedtimesForWake,
  caffeineRemaining,
  sleepEfficiency,
  sleepDebt,
} from "./circadian_formulas.js";

console.log(bedtimesForWake("06:30"));
console.log(caffeineRemaining(200, 10));      // 50
console.log(sleepEfficiency(420, 480));       // 87.5
console.log(sleepDebt([6.5, 7, 5.5, 8, 6]));  // 7
```

## Formulas

### 1. 90-minute sleep cycles

Sleep moves through repeating cycles of non-REM and REM sleep that last **about 90 minutes on average**. Calculators suggest bedtimes or wake times near the end of a cycle:

```text
bedtime   = wake_time - sleep_onset_latency - (cycles x cycle_length)
wake_time = bedtime   + sleep_onset_latency + (cycles x cycle_length)
```

Defaults: `cycle_length = 90` minutes, `sleep_onset_latency = 15` minutes. Clock arithmetic wraps around midnight.

| Cycles | Approx. sleep | Bedtime for 06:30 wake |
|---|---|---|
| 6 | 9.0 h | 21:15 |
| 5 | 7.5 h | 22:45 |
| 4 | 6.0 h | 00:15 |

Try it interactively: [Sleep Cycle Calculator](https://circadianiq.com/sleep-cycle-calculator/) · [Bedtime Calculator](https://circadianiq.com/bedtime-calculator/) · [Wake-Up Time Calculator](https://circadianiq.com/wake-up-time-calculator/)

### 2. Caffeine half-life

Caffeine is eliminated approximately by first-order kinetics:

```text
C(t) = C0 x (1/2) ^ (t / half_life)
```

- `C0`: dose in mg
- `t`: hours since intake
- `half_life`: default 5 hours (average in healthy adults; commonly cited range roughly 3-7 hours)

The inverse, hours until a dose falls below a threshold:

```text
t = half_life x log2(C0 / C_target)
```

Multiple drinks are summed, each decayed from its own intake time.

Try it interactively: [Caffeine Half-Life Calculator](https://circadianiq.com/caffeine-half-life-calculator/)

### 3. Sleep efficiency

```text
sleep_efficiency (%) = time_asleep / time_in_bed x 100
```

Around 85% or higher is commonly considered healthy for adults.

Try it interactively: [Sleep Efficiency Calculator](https://circadianiq.com/sleep-efficiency-calculator/)

### 4. Sleep debt

```text
sleep_debt = sum over days of max(0, target_hours - actual_hours)
```

By default, surplus sleep does not cancel earlier deficits. Pass `allow_surplus_offset=True` (Python) or `allowSurplusOffset = true` (JS) to allow offsets.

Try it interactively: [Sleep Debt Calculator](https://circadianiq.com/sleep-debt-calculator/)

## API reference

| Python | JavaScript | Description |
|---|---|---|
| `parse_time(hhmm)` | `parseTime(hhmm)` | `"HH:MM"` to minutes since midnight |
| `format_time(minutes)` | `formatTime(minutes)` | Minutes to `"HH:MM"`, wraps across midnight |
| `bedtimes_for_wake(wake_time, ...)` | `bedtimesForWake(wakeTime, options)` | Bedtimes for 6, 5, 4 cycles by default |
| `wake_times_for_bedtime(bedtime, ...)` | `wakeTimesForBedtime(bedtime, options)` | Wake times for 4, 5, 6 cycles by default |
| `caffeine_remaining(dose_mg, hours, half_life=5)` | `caffeineRemaining(doseMg, hours, halfLife=5)` | Remaining caffeine in mg |
| `total_caffeine(doses, at_hour, half_life=5)` | `totalCaffeine(doses, atHour, halfLife=5)` | Sum of multiple doses |
| `hours_until_caffeine_below(dose, threshold, half_life=5)` | `hoursUntilCaffeineBelow(dose, threshold, halfLife=5)` | Time to decay below a threshold |
| `sleep_efficiency(asleep_min, in_bed_min)` | `sleepEfficiency(asleepMin, inBedMin)` | Efficiency percentage |
| `sleep_debt(daily_hours, target=8, ...)` | `sleepDebt(dailyHours, target=8, ...)` | Accumulated debt in hours |

## Interactive CircadianIQ tools

Prefer a visual interface? The same ideas power the free tools on [CircadianIQ](https://circadianiq.com/):

- [All free sleep calculators](https://circadianiq.com/free-sleep-calculators/)
- [Chronotype Calculator](https://circadianiq.com/chronotype-calculator/)
- [Jet Lag Recovery Calculator](https://circadianiq.com/jet-lag-recovery-calculator/)
- [Shift Work Sleep Planner](https://circadianiq.com/shift-work-sleep-planner/)
- [Melatonin Timing Calculator](https://circadianiq.com/melatonin-timing-calculator/)
- [Circadian Rhythm Guide](https://circadianiq.com/circadian-rhythm/)

## Background and references

- Watson NF, et al. Recommended Amount of Sleep for a Healthy Adult: A Joint Consensus Statement of the American Academy of Sleep Medicine and Sleep Research Society. *Sleep*. 2015;38(6):843-844.
- Hirshkowitz M, et al. National Sleep Foundation's sleep time duration recommendations. *Sleep Health*. 2015;1(1):40-43.
- Drake C, Roehrs T, Shambroom J, Roth T. Caffeine effects on sleep taken 0, 3, or 6 hours before going to bed. *Journal of Clinical Sleep Medicine*. 2013;9(11):1195-1200.
- U.S. Food and Drug Administration. Spilling the Beans: How Much Caffeine is Too Much?
- Centers for Disease Control and Prevention. About Sleep.

## Contributing

Issues and pull requests are welcome, for example additional languages, tests, or documentation improvements.

## License

[MIT](LICENSE) © 2026 CircadianIQ
