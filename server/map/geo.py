# The flat map of the game: Lambert's conformal conic projection for Germany (the one of EPSG:4839), x to the east and z to the south in metres, origin at 51 N 10.5 E.
# The same formulas are in ../place.js. Distances are right to about 0.1 %, "north" of the map differs from true north by up to 4 degrees at the edges.
import math
import numpy as np
A, F = 6378137.0, 1 / 298.257222101; E = math.sqrt(F * (2 - F)); LAT0, LON0, S1, S2 = 51.0, 10.5, 48 + 2 / 3, 53 + 2 / 3
def _t(p): s = np.sin(p); return np.tan(math.pi / 4 - p / 2) / ((1 - E * s) / (1 + E * s)) ** (E / 2)
def _m(p): return np.cos(p) / np.sqrt(1 - (E * np.sin(p)) ** 2)
_r = math.radians; N = float((np.log(_m(_r(S1))) - np.log(_m(_r(S2)))) / (np.log(_t(_r(S1))) - np.log(_t(_r(S2))))); G = float(_m(_r(S1)) / (N * _t(_r(S1)) ** N)); R0 = float(A * G * _t(_r(LAT0)) ** N)
def fwd(lon, lat):
    r = A * G * _t(np.radians(lat)) ** N; th = N * np.radians(np.asarray(lon, float) - LON0); return r * np.sin(th), r * np.cos(th) - R0
def inv(x, z):
    y = np.asarray(z, float) + R0; x = np.asarray(x, float); r = np.hypot(x, y); th = np.arctan2(x, y); t = (r / (A * G)) ** (1 / N); p = math.pi / 2 - 2 * np.arctan(t)
    for _ in range(6): s = np.sin(p); p = math.pi / 2 - 2 * np.arctan(t * ((1 - E * s) / (1 + E * s)) ** (E / 2))
    return np.degrees(th / N) + LON0, np.degrees(p)
def turn(lon): return N * (lon - LON0)  # degrees between true north and north of the map: heading on the map = true heading - turn
