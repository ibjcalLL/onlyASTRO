# Astronomical time-scale acceptance contract

## Current contract

The current precision adapter accepts a UTC Julian Day while treating UTC as a proxy for UT1, then estimates TT−UT1 using the Astronomy Engine Espenak–Meeus Delta-T model. This is an approximation. It does not independently apply DUT1 (UT1−UTC), nor does it maintain a leap-second table for UTC/TAI/TT conversion.

## Required terminology

- **UTC**: civil time scale used for birth-time input and timestamp exchange.
- **UT1**: Earth-rotation time scale used by sidereal-time and Earth-orientation calculations.
- **TT**: Terrestrial Time used for dynamical ephemeris epochs.
- **DUT1**: UT1−UTC correction, which must not be silently assumed to be zero in a precision mode.
- **Delta-T**: TT−UT1, not TT−UTC. Any approximation that substitutes UTC for UT1 must state the assumption.

## Validation matrix

1. Verify UTC-to-UT1 and UT1-to-UTC conversion against authoritative DUT1 reference samples when a DUT1 source is integrated.
2. Verify UTC/TAI/TT relationships against a versioned leap-second table, including dates immediately before and after each selected transition.
3. Validate Delta-T against a documented authoritative historical series and record the uncertainty for each era.
4. Test the transition between historical measured values and future extrapolation; expose the model's valid range and uncertainty.
5. Test forward/inverse conversion round trips at the start, middle and end of each supported era.
6. Confirm converted epochs remain monotonic and reject invalid, non-finite and unsupported dates.
7. Record the time-scale provenance and model version in every ephemeris reference fixture.

## Release gate

A precision mode may claim full time-scale support only after DUT1 and leap-second handling are implemented from versioned authoritative data and tests demonstrate correct conversion across transition boundaries. The current UTC≈UT1 path must remain labelled approximate until then.

## Current status

Existing tests exercise the current Delta-T model wrapper, inverse iteration and basic round trips. They do not establish independent UTC/UT1/TT correctness, DUT1 support, leap-second handling or uncertainty bounds. Those remain open acceptance items.
