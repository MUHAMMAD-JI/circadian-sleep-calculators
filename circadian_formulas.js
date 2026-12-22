/**
 * circadian_formulas.js
 *
 * ES module with dependency-free reference implementations of common
 * sleep and circadian calculations:
 *
 * - 90-minute sleep cycle bedtimes and wake times
 * - caffeine half-life (first-order exponential decay)
 * - sleep efficiency
 * - sleep debt
 *
 * Clock times are handled as minutes since midnight with modular
 * arithmetic, so calculations that cross midnight work correctly.
 *
 * These formulas use population averages (~90-minute cycles, ~15-minute
 * sleep onset, ~5-hour caffeine half-life). Educational estimates only,
 * not medical advice.
 *
 * Interactive versions: https://circadianiq.com/free-sleep-calculators/
 * Project homepage:     https://circadianiq.com/
 *
 * License: MIT
 */

export const DAY_MINUTES = 24 * 60;

// ---------------------------------------------------------------------------
// Time helpers
// ---------------------------------------------------------------------------

/** Wrap any minute value into the range [0, 1440). */
export function normalizeMinutes(minutes) {
  return ((Math.round(minutes) % DAY_MINUTES) + DAY_MINUTES) % DAY_MINUTES;
}

/** Convert "HH:MM" (24-hour) to minutes since midnight. */
export function parseTime(hhmm) {
  const match = /^(\d{1,2}):(\d{2})$/.exec(String(hhmm).trim());
  if (!match) throw new Error("Expected time as 'HH:MM', got " + JSON.stringify(hhmm));
  const hours = Number(match[1]);
  const mins = Number(match[2]);
  if (hours > 23 || mins > 59) throw new Error("Time out of range: " + hhmm);
  return hours * 60 + mins;
}

/** Convert minutes since midnight to "HH:MM" (24-hour). */
export function formatTime(minutes) {
  const m = normalizeMinutes(minutes);
  return String(Math.floor(m / 60)).padStart(2, "0") + ":" + String(m % 60).padStart(2, "0");
}

function checkCycleParams(cycles, cycleMinutes, onsetMinutes) {
  if (!(cycleMinutes > 0) || onsetMinutes < 0) {
    throw new Error("cycleMinutes must be > 0 and onsetMinutes >= 0");
  }
  for (const n of cycles) {
    if (!(n > 0)) throw new Error("cycles must be positive");
  }
}

// ---------------------------------------------------------------------------
// 90-minute sleep cycles
// ---------------------------------------------------------------------------

/**
 * Suggest bedtimes that end near a cycle boundary before wakeTime.
 * bedtime = wake - onsetMinutes - cycles * cycleMinutes
 */
export function bedtimesForWake(
  wakeTime,
  { cycles = [6, 5, 4], cycleMinutes = 90, onsetMinutes = 15 } = {},
) {
  checkCycleParams(cycles, cycleMinutes, onsetMinutes);
  const wake = parseTime(wakeTime);
  return cycles.map((n) => ({
    cycles: n,
    sleepHours: Math.round((n * cycleMinutes / 60) * 100) / 100,
    bedtime: formatTime(wake - onsetMinutes - n * cycleMinutes),
  }));
}

/**
 * Suggest wake times that fall near a cycle boundary after bedtime.
 * wake = bedtime + onsetMinutes + cycles * cycleMinutes
 */
export function wakeTimesForBedtime(
  bedtime,
  { cycles = [4, 5, 6], cycleMinutes = 90, onsetMinutes = 15 } = {},
) {
  checkCycleParams(cycles, cycleMinutes, onsetMinutes);
  const bed = parseTime(bedtime);
  return cycles.map((n) => ({
    cycles: n,
    sleepHours: Math.round((n * cycleMinutes / 60) * 100) / 100,
    wakeTime: formatTime(bed + onsetMinutes + n * cycleMinutes),
  }));
}

// ---------------------------------------------------------------------------
// Caffeine half-life
// ---------------------------------------------------------------------------

/**
 * Remaining caffeine (mg) after hoursElapsed.
 * C(t) = C0 * (1/2) ** (t / halfLifeHours)
 */
export function caffeineRemaining(doseMg, hoursElapsed, halfLifeHours = 5) {
  if (doseMg < 0 || hoursElapsed < 0) throw new Error("doseMg and hoursElapsed must be non-negative");
  if (!(halfLifeHours > 0)) throw new Error("halfLifeHours must be positive");
  return doseMg * Math.pow(0.5, hoursElapsed / halfLifeHours);
}

/**
 * Sum remaining caffeine from multiple doses at atHour.
 * doses: array of { hour, mg } on a continuous hour scale (14.5 = 14:30).
 */
export function totalCaffeine(doses, atHour, halfLifeHours = 5) {
  return doses
    .filter((d) => d.hour <= atHour)
    .reduce((sum, d) => sum + caffeineRemaining(d.mg, atHour - d.hour, halfLifeHours), 0);
}

/**
 * Hours until a dose decays below thresholdMg.
 * t = halfLife * log2(C0 / Ctarget)
 */
export function hoursUntilCaffeineBelow(doseMg, thresholdMg, halfLifeHours = 5) {
  if (!(thresholdMg > 0)) throw new Error("thresholdMg must be positive");
  if (!(halfLifeHours > 0)) throw new Error("halfLifeHours must be positive");
  if (doseMg <= thresholdMg) return 0;
  return halfLifeHours * Math.log2(doseMg / thresholdMg);
}

// ---------------------------------------------------------------------------
// Sleep efficiency and sleep debt
// ---------------------------------------------------------------------------

const round1 = (x) => Math.round(x * 10) / 10;
const round2 = (x) => Math.round(x * 100) / 100;

/**
 * Sleep efficiency (%) = time asleep / time in bed * 100.
 * Around 85% or higher is commonly considered healthy for adults.
 */
export function sleepEfficiency(asleepMinutes, inBedMinutes) {
  if (!(inBedMinutes > 0)) throw new Error("inBedMinutes must be positive");
  if (asleepMinutes < 0) throw new Error("asleepMinutes must be non-negative");
  if (asleepMinutes > inBedMinutes) throw new Error("asleepMinutes cannot exceed inBedMinutes");
  return round1((asleepMinutes / inBedMinutes) * 100);
}

/**
 * Accumulated sleep debt in hours.
 * By default only shortfalls count; set allowSurplusOffset to let surplus
 * sleep reduce the total.
 */
export function sleepDebt(dailySleepHours, targetHours = 8, allowSurplusOffset = false) {
  if (!(targetHours > 0)) throw new Error("targetHours must be positive");
  let debt = 0;
  for (const hours of dailySleepHours) {
    if (hours < 0) throw new Error("sleep hours must be non-negative");
    const diff = targetHours - hours;
    debt += allowSurplusOffset ? diff : Math.max(0, diff);
  }
  return round2(debt);
}
