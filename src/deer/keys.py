# Red deer (Cervus elaphus) back cross-section outlines in cm (u = lateral, v = up; origin = midline at vertebral-canal level).
# 13 thoracic ribs (stations 1..13) + 6 lumbar vertebrae (stations 14..19), matching the cow station grid.
# Reference: ~140 kg adult stag (12th/13th-rib longissimus ~7.0 cm wide x 4.6 cm deep, EMA ~26-29 cm2,
# ultra-lean <1.5% IMF, only 1-4 mm subcutaneous fat, prominent dorsal silverskin).
import numpy as np, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import resample

def el(cx, cy, rx, ry, rot=0, n=12):
    a = np.linspace(np.pi, -np.pi, n, endpoint=False); c, s = np.cos(rot), np.sin(rot)
    x = rx * np.cos(a); y = ry * np.sin(a)
    return np.stack([cx + x * c - y * s, cy + x * s + y * c], 1).tolist()

K = {}
# Longissimus thoracis et lumborum (Backstrap): ~3.5x2.5 at T1 -> ~7.0x4.6 (27 cm2) at T12-L3 -> tapers at L6
K['long'] = {
    0.5: el(2.6, 1.3, 1.0, 1.3),
    3.0: el(3.0, 2.0, 1.4, 1.8),
    5.5: [(1.7, 0.7), (1.8, 2.3), (2.2, 3.6), (3.1, 4.3), (4.4, 4.1), (5.2, 3.0), (5.3, 1.7), (4.5, 0.8), (3.2, 0.3), (2.1, 0.4)],
    8.5: [(1.3, 0.7), (1.4, 2.3), (2.1, 3.7), (3.4, 4.5), (5.0, 4.6), (6.4, 3.9), (7.1, 2.7), (6.9, 1.4), (5.7, 0.5), (4.0, 0.2), (2.2, 0.3)],
    12.0: [(1.2, 0.7), (1.3, 2.3), (2.0, 3.7), (3.4, 4.6), (5.2, 4.8), (6.8, 4.2), (7.6, 2.9), (7.3, 1.5), (6.0, 0.6), (4.2, 0.2), (2.3, 0.2)],
    15.0: [(1.3, 0.6), (1.3, 2.1), (2.0, 3.5), (3.3, 4.4), (5.1, 4.5), (6.7, 3.9), (7.5, 2.6), (7.1, 1.4), (5.7, 0.6), (3.9, 0.3), (2.2, 0.3)],
    17.5: [(1.4, 0.7), (1.4, 1.9), (2.1, 2.9), (3.3, 3.4), (4.9, 3.3), (6.2, 2.7), (6.7, 1.8), (6.1, 1.0), (4.7, 0.6), (2.8, 0.4)],
    19.5: el(3.4, 1.5, 1.8, 0.9)
}
# Spinalis dorsi: slender crescent arching over eye in front/mid rack, tapers out by rib 11-12
K['spin'] = {
    2.0: el(1.2, 5.2, 0.7, 1.7),
    5.0: [(0.6, 4.5), (0.6, 6.2), (0.9, 7.4), (1.8, 7.4), (3.0, 6.6), (3.8, 5.4), (3.4, 4.8), (2.2, 4.7), (1.2, 4.2)],
    8.5: [(0.5, 3.8), (0.6, 5.2), (1.2, 5.9), (2.6, 5.8), (4.4, 5.3), (5.6, 4.6), (5.2, 4.3), (3.6, 4.7), (2.0, 4.4), (1.0, 3.5)],
    11.0: [(0.6, 3.6), (0.8, 4.6), (1.7, 5.1), (3.2, 5.0), (4.4, 4.6), (4.0, 4.3), (2.6, 4.5), (1.3, 3.8)],
    12.3: el(1.4, 4.3, 0.4, 0.4)
}
# Complexus (semispinalis capitis): stout rut-swollen neck extensor reaching into ribs 1-5
K['comp'] = {
    0.5: el(1.3, 3.0, 0.9, 2.5),
    4.5: [(0.9, 0.7), (0.9, 2.6), (1.1, 4.4), (1.8, 4.7), (2.4, 3.7), (2.1, 2.0), (1.7, 0.6)],
    6.5: el(1.1, 2.2, 0.35, 0.9),
    7.6: el(1.1, 2.0, 0.16, 0.38)
}
# Multifidus: narrow strip along tall thoracic/lumbar spines
K['mult'] = {
    0.5: el(0.55, 2.0, 0.28, 1.5),
    5.0: [(0.32, 0.4), (0.32, 2.5), (0.38, 4.6), (0.70, 4.7), (0.95, 3.0), (0.95, 1.4), (0.82, 0.4)],
    10.0: [(0.32, 0.25), (0.32, 1.8), (0.38, 3.4), (0.70, 3.5), (1.05, 2.2), (1.05, 1.0), (0.90, 0.25)],
    15.5: [(0.32, 0.25), (0.35, 1.9), (0.48, 3.7), (0.95, 4.1), (1.35, 3.2), (1.20, 1.7), (0.95, 0.25)],
    19.8: el(0.8, 1.9, 0.4, 1.0)
}
# Iliocostalis: slim outer ribbon on ribs
K['ilio'] = {
    2.5: el(4.5, -0.2, 0.5, 0.8, 0.4),
    5.5: [(5.2, 0.2), (5.8, 1.0), (6.5, 0.8), (6.9, -0.2), (6.5, -0.9), (5.7, -0.5)],
    10.0: [(7.1, 0.5), (7.7, 1.4), (8.4, 1.1), (8.7, 0.1), (8.4, -0.5), (7.6, -0.1)],
    13.5: [(7.5, 0.6), (8.0, 1.3), (8.6, 1.0), (8.8, 0.2), (8.3, -0.2), (7.7, 0.1)],
    15.2: el(8.1, 0.5, 0.20, 0.22)
}
# Psoas major (venison tenderloin): starts at T13, peaks ~3.4x2.4 cm at L5-L6
K['psoas'] = {
    12.9: el(1.7, -1.5, 0.35, 0.28),
    14.2: el(2.2, -1.8, 1.0, 0.72),
    16.0: el(2.8, -2.2, 1.7, 1.15),
    17.8: el(3.3, -2.6, 2.2, 1.50, -0.08),
    19.2: el(3.8, -3.1, 2.1, 1.45, -0.20),
    20.5: el(4.4, -4.0, 1.5, 1.15, -0.35)
}
# Gluteus medius (appears at L5-L6)
K['glut'] = {
    17.0: el(3.5, 4.1, 0.45, 0.22),
    18.2: [(1.8, 3.0), (2.4, 4.3), (4.0, 4.6), (5.8, 4.1), (6.6, 3.0), (5.5, 2.7), (3.6, 2.9)],
    19.6: [(1.6, 2.2), (2.3, 4.0), (4.2, 4.5), (6.3, 3.9), (7.4, 2.5), (6.4, 1.5), (4.4, 1.7)]
}

NP = 36
R = {k: (np.array(sorted(d)), np.stack([resample(d[s], NP) for s in sorted(d)])) for k, d in K.items()}

def filet(L, T, gap=0.16):
    under = lambda u: np.interp(u, [0.85, 1.5, 2.2, 3.2, 4.6, 6.2], [-0.75, -0.70, -0.55, -0.40, -0.30, -0.14]) - gap
    body = lambda v: np.interp(-v, [0.75, 1.25, 1.9, 2.5, 3.0], [1.60, 1.50, 1.32, 1.02, 0.72])
    th = lambda t: T * np.interp(t, [0, .12, .30, .50, .70, .86, .95, 1], [.82, .96, 1, .92, .70, .44, .22, .09])
    u0 = body(under(1.5)); tip = u0 + L; low = under(u0) - T * .84
    P = [(body(v), v) for v in np.linspace((under(u0) + low) / 2, under(u0) - .08, 3)]
    P += [(u, under(u)) for u in np.linspace(u0 + .20, tip - .20, 6)] + [(tip, under(tip) - th(1) / 2)]
    P += [(u, under(u) - th((u - u0) / L)) for u in np.linspace(tip - .16, u0 + .20, 8)] + [(body(low + .08) + .03, low + .08)]
    return [(float(a), float(b)) for a, b in P]

FACE = {'psoas': {12.9: filet(1.0, 0.45), 13.5: filet(2.3, 1.05), 14.5: filet(3.2, 1.45), 16.0: filet(4.1, 1.90), 17.5: filet(4.7, 2.25), 19.0: filet(4.5, 2.15)}}
RF = {**R, **{k: (np.array(sorted(d)), np.stack([resample(d[s], NP) for s in sorted(d)])) for k, d in FACE.items()}}

def face_keys():
    return {k: dict(s=[float(x) for x in S], p=[np.round(q, 2).ravel().tolist() for q in Pn]) for k, (S, Pn) in RF.items()}
