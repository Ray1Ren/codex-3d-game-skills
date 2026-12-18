// Small analytic responses, not a collision solver. Metres, seconds, radians.
// Normalized inputs: intensity, exposure to rain, wetness, hit strength, along.
// hit = {time, x, z, strength, along, across}; across is signed in [-1, 1].
const sat = x => Math.min(1, Math.max(0, x));

export function wetness(value, dt, intensity, exposure, soak=2, dry=40) {
  if (![value,dt,intensity,exposure,soak,dry].every(Number.isFinite) ||
      dt < 0 || soak <= 0 || dry <= 0) throw new RangeError("invalid wetness input");
  const incoming = sat(intensity)*sat(exposure)/soak;
  const rate = incoming+1/dry;
  const old = sat(value);
  return old + (incoming/rate-old)*(-Math.expm1(-rate*dt));
}

export function leafKick(hit, now, stiffness=1) {
  if (!Number.isFinite(stiffness) || stiffness <= 0) throw new RangeError("invalid stiffness");
  const t = now-hit.time;
  if (t < 0) return {bend:0, twist:0, film:0};
  const a = sat(hit.strength), k = Math.sqrt(stiffness);
  const leverage = a*sat(hit.along);
  return {
    bend: .18*leverage*Math.exp(-5*t)*Math.sin(17*k*t)/k,
    twist: .26*leverage*(2*sat(.5+.5*hit.across)-1)*Math.exp(-8*t)*Math.sin(32*k*t)/k,
    film: a*Math.exp(-3*t)
  };
}

export function puddleHit(hit, now, x, z, speed=.52) {
  if (!Number.isFinite(speed) || speed <= 0) throw new RangeError("invalid wave speed");
  const age = now-hit.time, a = sat(hit.strength);
  if (age < 0) return {height:0, jet:0, radius:0};
  const radius = speed*age, r = Math.hypot(x-hit.x, z-hit.z);
  const d = (r-radius)/.018;
  const envelope = a*Math.exp(-3*age)*(1-Math.exp(-120*age));
  const height = .003*envelope*Math.cos(3*d)*Math.exp(-d*d);
  // Jet is a single height at the impact centre. Emit it once per impact.
  const jet = Math.max(0, (1.1*Math.sqrt(a)-4.905*age)*age);
  return {height, jet, radius};
}

export function thunderStart(flashTime, metres, recordedOnset=0) {
  if (![flashTime,metres,recordedOnset].every(Number.isFinite) ||
      metres < 0 || recordedOnset < 0) throw new RangeError("invalid propagation input");
  return flashTime + metres/343 - recordedOnset;
}
