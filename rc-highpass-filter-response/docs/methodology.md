# Methodology

This document is a typed transcription of the theory and derivation
worked out by hand in the lab notebook (Experiment No. 2, "To study the
low frequency response circuits and calculate their cutoff frequencies
and perform the necessary error analysis"). It is kept as a standalone
reference so the physics doesn't live only inside code comments.

## 1. Circuit

A first-order RC high-pass filter with a resistive load:

```
Vi --[R]--[C]--+-------o Vo
               |
              [R_L]
               |
              GND
```

- `R` -- series resistor
- `C` -- coupling capacitor
- `R_L` -- load resistor, across which the output `Vo` is measured

## 2. Theory

A high-pass filter blocks low-frequency signals below its cutoff
frequency and passes high-frequency signals above it.

**Impedances**

- Resistor: `Z_R = R`
- Load resistor: `Z_RL = R_L`
- Capacitor: `Z_C = 1/(jwC) = -j Xc`, where `Xc = 1/(wC) = 1/(2*pi*f*C)`

**Total impedance** (series combination):

```
Z = (R + R_L) - j*Xc
|Z| = sqrt((R + R_L)^2 + Xc^2)
```

**Limiting behaviour**

- At very high frequency, `f -> infinity`, so `Xc -> 0` and the
  capacitor behaves like a short circuit (a wire). Only the two
  resistors remain in series, and by the voltage divider rule:

  ```
  (Vo)_max = Vi * R_L / (R + R_L)
  ```

- At very low frequency, the capacitor behaves like an open circuit
  (very high impedance), so almost all of `Vi` drops across the
  capacitor and `Vo -> 0`.

**Gain**

The output voltage across the load resistor is:

```
Vo = Vi * R_L / |Z| = Vi * R_L / sqrt((R + R_L)^2 + Xc^2)
```

so the voltage gain of the circuit is:

```
Av = Vo / Vi = R_L / sqrt((R + R_L)^2 + Xc^2)
```

**Lower cutoff frequency**

By definition, the cutoff frequency is where the output falls to
`1/sqrt(2) = 0.707` of its maximum value:

```
Vo = (Vo)_max / sqrt(2)
```

Equating the two gain expressions and squaring both sides:

```
(R + R_L)^2 + Xc^2 = 2 * (R + R_L)^2
Xc^2 = (R + R_L)^2
Xc = R + R_L
```

Since `Xc = 1/(2*pi*f_c*C)`:

```
f_c = 1 / (2*pi*(R + R_L)*C)
```

## 3. Gain in decibels

The decibel is originally defined in terms of power:

```
Power gain (dB) = 10*log10(Po/Pi)
```

Since electrical power `P = V^2/R`, and using the *same* resistance for
input and output power (so R cancels):

```
Po/Pi = (Vo/Vi)^2 = Av^2
```

so:

```
Gain (dB) = 10*log10(Av^2) = 20*log10(Av)
```

Substituting the gain expression:

```
Gain (dB) = 20*log10( R_L / sqrt((R + R_L)^2 + Xc^2) )
```

At the cutoff frequency, `Av/Av_max = 0.707`, giving
`20*log10(0.707) ~ -3 dB` -- hence "the -3 dB point" and "half-power
frequency" as alternate names for the cutoff frequency (at cutoff, the
*power* Po drops to exactly half its maximum value).

## 4. Error propagation for f_c

Starting from `f_c = 1 / (2*pi*(R + R_L)*C)`, take the natural log of
both sides:

```
ln(f_c) = -ln(2*pi) - ln(R + R_L) - ln(C)
```

Differentiating (standard propagation-of-error treatment, where each
term is treated as an independent random variable):

```
Δf_c / f_c = Δ(R+R_L)/(R+R_L) + ΔC/C     (naive/linear form)
```

Combined in quadrature (standard practice for independent
uncertainties, and the form used in the final calculation):

```
(Δf_c/f_c)^2 = ( Δ(R+R_L)/(R+R_L) )^2 + (ΔC/C)^2
```

where, since `R` and `R_L` are independent,

```
Δ(R+R_L) = sqrt(ΔR^2 + ΔR_L^2)
```

`ΔR`, `ΔR_L`, and `ΔC` are taken from standard component tolerances
(TODO: replace with the tolerances actually printed on your components,
if available, rather than the generic 5%/5%/10% assumption used here).

See `src/rc_filter.cutoff_frequency_uncertainty()` for the implementation.
