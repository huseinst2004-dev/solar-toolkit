# Sun position

`solar_toolkit.sun` implements the NOAA solar calculator equations, which are based on Jean Meeus, *Astronomical Algorithms*.

## Steps

1. Convert the aware datetime to UTC and compute Julian centuries `T` since J2000.0.
2. Geometric mean longitude `L0` and anomaly `M` of the sun, then the equation of centre `C`.
3. Apparent longitude `lambda = L0 + C - 0.00569 - 0.00478 sin(125.04 - 1934.136 T)`.
4. Corrected obliquity `eps`, then declination `delta = asin(sin eps * sin lambda)`.
5. Equation of time from `y = tan^2(eps / 2)`.
6. True solar time = UTC minutes + equation of time + 4 * longitude; hour angle `H = TST / 4 - 180`.
7. `cos(zenith) = sin(lat) sin(delta) + cos(lat) cos(delta) cos(H)`; azimuth follows from the spherical triangle and is measured clockwise from north.

## Sunrise and sunset

The sun is on the horizon when its zenith is 90.833 degrees (0.833 degrees for refraction and the solar disc). Solving for the hour angle gives `cos(H0) = cos(90.833) / (cos(lat) cos(delta)) - tan(lat) tan(delta)`. If the value is above 1 the sun never rises; below -1 it never sets.

## Validation

`tests/test_sun_vs_pvlib.py` compares elevation (within 0.05 degree) and azimuth (within 0.2 degree) with pvlib's NREL SPA at five sites over a full year, with refraction disabled so both are geometric. `tests/test_sun_declination.py` and `tests/test_sun_times.py` check solstice declination, the equation-of-time extremes and day lengths.
