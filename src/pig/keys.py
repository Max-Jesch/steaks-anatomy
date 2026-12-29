# Pig back cross-section outlines in cm (u = lateral, v = up; origin = midline at vertebral-canal level).
# 14 thoracic ribs (stations 1..14) + 6 lumbar vertebrae (stations 15..20).
# Reference: ~115 kg market hog (10th-rib longissimus eye area ~45 cm2, ~8.5-9.5 cm wide x 5.5-6.2 cm deep,
# subcutaneous 3-layer backfat ~1.2-2.0 cm above eye). Sources: UNL Porcine Myology, Kauffman & St. Clair (1965).
import numpy as np, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import resample

def el(cx, cy, rx, ry, rot=0, n=12):
    a = np.linspace(np.pi, -np.pi, n, endpoint=False); c, s = np.cos(rot), np.sin(rot)
    x = rx * np.cos(a); y = ry * np.sin(a)
    return np.stack([cx + x * c - y * s, cy + x * s + y * c], 1).tolist()

K = {}
# Longissimus thoracis et lumborum: ~25-35 cm2 at T4-5, peaking ~45-48 cm2 at T10-L3, tapering at L6-S1
K['long'] = {
    0.5: el(3.2, 1.5, 1.3, 1.5),
    2.5: el(3.5, 2.3, 1.9, 2.2),
    4.5: [(2.2, 0.8), (2.3, 2.6), (2.9, 4.3), (4.2, 5.2), (5.8, 5.1), (6.9, 3.8), (7.0, 2.1), (6.1, 0.9), (4.4, 0.4), (2.9, 0.5)],
    7.0: [(1.6, 0.9), (1.7, 2.8), (2.5, 4.4), (4.1, 5.4), (6.2, 5.6), (8.0, 4.9), (9.0, 3.4), (8.8, 1.8), (7.5, 0.6), (5.4, 0.2), (3.1, 0.3)],
    10.5: [(1.4, 0.9), (1.5, 2.8), (2.4, 4.5), (4.2, 5.6), (6.5, 5.9), (8.6, 5.3), (9.8, 3.8), (9.6, 2.1), (8.3, 0.9), (6.1, 0.3), (3.5, 0.2)],
    14.0: [(1.5, 0.8), (1.6, 2.7), (2.5, 4.3), (4.3, 5.4), (6.6, 5.7), (8.7, 5.1), (9.9, 3.6), (9.6, 1.9), (8.2, 0.8), (6.0, 0.3), (3.4, 0.3)],
    16.5: [(1.6, 0.7), (1.6, 2.5), (2.4, 4.1), (4.1, 5.1), (6.3, 5.3), (8.4, 4.7), (9.5, 3.2), (9.1, 1.7), (7.6, 0.8), (5.4, 0.4), (3.1, 0.4)],
    19.0: [(1.7, 0.8), (1.7, 2.2), (2.5, 3.4), (4.0, 4.0), (5.9, 3.9), (7.6, 3.2), (8.4, 2.1), (7.8, 1.2), (6.1, 0.7), (3.8, 0.5)],
    21.0: el(4.2, 1.8, 2.2, 1.1)
}
# Spinalis dorsi (thickest at blade/collar end, fades out by rib 12-13)
K['spin'] = {
    1.0: el(1.6, 6.2, 1.0, 2.0),
    4.5: [(0.7, 5.2), (0.7, 7.2), (1.2, 8.6), (2.4, 8.7), (4.0, 7.8), (5.2, 6.3), (5.0, 5.4), (3.4, 5.5), (1.8, 5.0)],
    7.5: [(0.6, 4.7), (0.7, 6.4), (1.4, 7.3), (3.0, 7.2), (5.2, 6.6), (7.0, 5.6), (6.8, 5.2), (4.8, 5.6), (2.8, 5.2), (1.4, 4.3)],
    10.5: [(0.7, 4.5), (0.9, 5.8), (2.0, 6.4), (3.8, 6.4), (5.6, 6.0), (5.4, 5.6), (3.6, 5.7), (1.9, 4.9)],
    12.8: el(1.8, 5.2, 0.55, 0.5)
}
# Complexus (semispinalis capitis — prominent in blade/collar chops ribs 1-5)
K['comp'] = {
    0.5: el(1.6, 3.4, 1.1, 2.6),
    4.0: [(1.1, 0.8), (1.1, 2.9), (1.4, 4.9), (2.3, 5.2), (3.0, 4.1), (2.7, 2.2), (2.2, 0.7)],
    6.2: el(1.4, 2.4, 0.45, 1.1),
    7.6: el(1.4, 2.2, 0.2, 0.45)
}
# Multifidus (thin medial strip along spinous processes)
K['mult'] = {
    0.5: el(0.7, 2.2, 0.35, 1.6),
    4.5: [(0.4, 0.5), (0.4, 2.8), (0.5, 5.2), (0.9, 5.3), (1.2, 3.5), (1.2, 1.6), (1.0, 0.5)],
    10.5: [(0.4, 0.3), (0.4, 2.1), (0.5, 4.0), (0.9, 4.1), (1.3, 2.7), (1.3, 1.2), (1.1, 0.3)],
    16.5: [(0.4, 0.3), (0.4, 2.2), (0.6, 4.4), (1.2, 4.8), (1.7, 3.8), (1.5, 2.0), (1.2, 0.3)],
    21.0: el(1.0, 2.2, 0.5, 1.2)
}
# Iliocostalis (lateral rib strap)
K['ilio'] = {
    2.5: el(5.6, -0.2, 0.7, 1.0, 0.4),
    5.5: [(6.5, 0.3), (7.3, 1.3), (8.2, 1.0), (8.7, -0.2), (8.2, -1.1), (7.1, -0.6)],
    10.5: [(9.2, 0.7), (9.9, 1.8), (10.8, 1.4), (11.2, 0.2), (10.8, -0.6), (9.8, -0.1)],
    14.5: [(9.6, 0.8), (10.2, 1.6), (10.9, 1.2), (11.2, 0.3), (10.6, -0.2), (9.8, 0.2)],
    16.5: el(10.3, 0.6, 0.25, 0.28)
}
# Psoas major (pork tenderloin — starts at last thoracic rib T14, peaks at L4-L6)
K['psoas'] = {
    14.2: el(2.1, -1.8, 0.5, 0.35),
    15.5: el(2.7, -2.1, 1.3, 0.9),
    17.0: el(3.4, -2.5, 2.1, 1.4),
    18.5: el(4.0, -2.9, 2.7, 1.8, -0.08),
    20.0: el(4.6, -3.4, 2.8, 1.9, -0.18),
    21.5: el(5.4, -4.4, 2.0, 1.5, -0.35)
}
# Gluteus medius (appears at sirloin end L5-L6 overlapping longissimus)
K['glut'] = {
    18.2: el(4.2, 4.9, 0.6, 0.3),
    19.5: [(2.2, 3.6), (3.0, 5.1), (5.0, 5.5), (7.2, 4.9), (8.2, 3.6), (6.8, 3.2), (4.5, 3.5)],
    21.0: [(2.0, 2.6), (2.8, 4.8), (5.2, 5.4), (7.8, 4.6), (9.2, 3.0), (8.0, 1.8), (5.4, 2.0)]
}

NP = 36
R = {k: (np.array(sorted(d)), np.stack([resample(d[s], NP) for s in sorted(d)])) for k, d in K.items()}

def filet(L, T, gap=0.20):
    under = lambda u: np.interp(u, [1.0, 1.8, 2.6, 3.8, 5.5, 7.5], [-0.88, -0.82, -0.65, -0.48, -0.36, -0.18]) - gap
    body = lambda v: np.interp(-v, [0.9, 1.5, 2.3, 3.0, 3.5], [1.90, 1.78, 1.55, 1.20, 0.85])
    th = lambda t: T * np.interp(t, [0, .12, .30, .50, .70, .86, .95, 1], [.82, .96, 1, .92, .70, .44, .22, .09])
    u0 = body(under(1.8)); tip = u0 + L; low = under(u0) - T * .84
    P = [(body(v), v) for v in np.linspace((under(u0) + low) / 2, under(u0) - .10, 3)]
    P += [(u, under(u)) for u in np.linspace(u0 + .25, tip - .25, 6)] + [(tip, under(tip) - th(1) / 2)]
    P += [(u, under(u) - th((u - u0) / L)) for u in np.linspace(tip - .2, u0 + .25, 8)] + [(body(low + .10) + .04, low + .10)]
    return [(float(a), float(b)) for a, b in P]

FACE = {'psoas': {14.2: filet(1.2, 0.55), 14.8: filet(2.8, 1.3), 15.8: filet(4.0, 1.85), 17.0: filet(4.9, 2.3), 18.2: filet(5.5, 2.7), 19.5: filet(5.8, 2.9), 20.8: filet(5.4, 2.7)}}
RF = {**R, **{k: (np.array(sorted(d)), np.stack([resample(d[s], NP) for s in sorted(d)])) for k, d in FACE.items()}}

def face_keys():
    return {k: dict(s=[float(x) for x in S], p=[np.round(q, 2).ravel().tolist() for q in Pn]) for k, (S, Pn) in RF.items()}
