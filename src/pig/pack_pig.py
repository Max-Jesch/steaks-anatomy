"""Packs ~/Projects/pig-anatomy/out/final into src/pig/data.json for Steak's Anatomy.
Run with the model venv:
  ../../cow-anatomy/tools/venv/bin/python pig/pack_pig.py ../../pig-anatomy
"""
import numpy as np, json, sys, re, zlib, base64, os
from scipy.spatial import cKDTree
from scipy import ndimage as ndi
from skimage.measure import marching_cubes
import manifold3d as m3

ROOT = os.path.abspath(sys.argv[1])
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../anatomy/pipeline')))
sys.path.insert(0, __import__('os').path.expanduser('~/Projects/cow-anatomy/pipeline'))
import export_light as XL
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from keys import face_keys, NP

FACES = int(sys.argv[2]) if len(sys.argv) > 2 else 230000
YSHIFT = 0.35
W = {p['id']: p for p in XL.load(ROOT + '/out/final')}
for p in W.values():
    p['v'] = p['v'].astype(float) - [0, YSHIFT, 0]
V = lambda n: W[n]['v']

# ---------- spine stations: 0=C7, 1..14=T1..T14, 15..20=L1..L6, 21=S1
def body_x(n):
    v = V(n)
    return float(v[v[:, 1] < v[:, 1].min() + 0.03][:, 0].mean())

def rib_x(i):
    v = V(f'rib{i}')
    q = v[v[:, 1] > v[:, 1].max() - 0.04]
    return float(q[:, 0].mean()) if len(q) else float(v[:, 0].mean())

ST = [body_x('C7')] + [(body_x(f'T{i}') + rib_x(i)) / 2 for i in range(1, 15)] + [body_x(f'L{i}') for i in range(1, 7)]
ST += [2 * ST[-1] - ST[-2]]
st = lambda s: float(np.interp(s, range(len(ST)), ST))

cord = V('spinal_cord')
def canal_y(x):
    q = cord[np.abs(cord[:, 0] - x) < 0.015]
    if len(q): return float(q[:, 1].mean())
    j = np.argmin(np.abs(cord[:, 0] - x))
    return float(cord[j, 1])
CANAL = [canal_y(x) for x in ST]
canal = lambda s: float(np.interp(s, range(len(ST)), CANAL))

# ---------- cutting planes
KNIFE = 0.0006
class Cut:
    def __init__(s, n, p):
        s.n = np.array(n, float) / np.linalg.norm(n)
        s.d = float(s.n @ np.array(p, float))
    front = property(lambda s: (s.n, s.d + KNIFE))
    back = property(lambda s: (-s.n, -s.d + KNIFE))

across = lambda s: Cut((1, 0, 0), (st(s), 0, 0))
def line(p, q):
    d = np.subtract(p, q)
    return Cut((-d[1], d[0], 0), (*p, 0))

C4 = across(4.5)    # DLG Nacken / Stielkotelett border (between ribs 4 & 5)
C14 = across(14.5)  # Last rib / Lumbar L1 border
NECK = across(0.4)
RIBLINE = line((st(5), canal(5) - 0.115), (st(14), canal(14) - 0.115))  # Baby back ribs above vs spareribs below

def pl(h): return tuple(float(x) for x in h[0]), float(h[1])
def solid(p): return m3.Manifold(m3.Mesh(p['v'].astype(np.float32), p['f'].astype(np.uint32)))

# ---------- extra shapes: pigtail meat, trotters soft wrap, and giving fatback/jowl fibre UVs
def field_mesh(f, lo, h):
    v, t, _, _ = marching_cubes(np.pad(f, 1, constant_values=-0.008), 0)
    return v * h + lo - h, t[:, ::-1]

def extra(id, name, latin, v, f, fib, w, mirror=True):
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    if np.einsum('ij,ij->i', a - v.mean(0), np.cross(b - v.mean(0), c - v.mean(0))).sum() < 0:
        f = f[:, ::-1]
    W[id] = dict(id=id, en=name, latin=latin, system='muscle', v=v, f=f.astype(np.int64),
                 mirror=mirror, w=w, uv=fib, ten=np.zeros(len(v)))

def tube(P, ra, rb, up, h=0.0022):
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12
    U = up - (T @ up)[:, None] * T; U /= np.linalg.norm(U, axis=1)[:, None] + 1e-12
    S = np.cross(T, U); m = max(ra.max(), rb.max()) + 0.008
    lo = P.min(0) - m; n = np.ceil((P.max(0) + m - lo) / h).astype(int) + 1
    G = np.stack(np.meshgrid(*[lo[i] + h * np.arange(n[i]) for i in range(3)], indexing='ij'), -1).reshape(-1, 3)
    d, j = cKDTree(P).query(G); x = G - P[j]
    q = np.sqrt(((x * U[j]).sum(1) / ra[j]) ** 2 + ((x * S[j]).sum(1) / rb[j]) ** 2 + ((x * T[j]).sum(1) / np.minimum(ra, rb)[j]) ** 2)
    return ((1 - q) * np.minimum(ra, rb)[j]).reshape(n), lo, h

along = lambda P: np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
def curve_uv(v, P, S):
    _, j = cKDTree(P).query(v)
    return np.c_[along(P)[j], ((v - P[j]) * S).sum(1)]

# Convert fatback and jowl from integument to pickable muscle-slot parts with clean UVs
for fk in ('fatback', 'jowl'):
    p = W[fk]
    v = p['v']
    p['system'] = 'muscle'
    p['uv'] = np.c_[v[:, 0] - v[:, 0].min(), v[:, 1] - v[:, 1].min()]
    p['ten'] = np.zeros(len(v))
    p['w'] *= 1.3

# Pigtail meat around Ca1..Ca18
c_tail = np.array([V(f'Ca{i}').mean(0) for i in range(1, 19)])
s_t = along(c_tail); u_t = np.linspace(0, s_t[-1], 140)
P_t = np.stack([ndi.gaussian_filter1d(np.interp(u_t, s_t, c_tail[:, k]), 3, mode='nearest') for k in range(3)], 1)
r_t = np.interp(u_t / s_t[-1], [0, 0.25, 0.7, 1.0], [0.015, 0.011, 0.007, 0.0035])
ft, lot, ht = tube(P_t, r_t, r_t, np.array([0, 1., 0]), 0.0018)
vt, tt = field_mesh(ft, lot, ht)
extra('+pigtail', "Pig's tail", 'Cauda', vt, tt, curve_uv(vt, P_t, np.array([0, 1., 0])), 0.04 ** 0.72, False)

# Trotters: soft tissue cuff wrapping distal fore & hind feet (metacarpals/metatarsals & phalanges)
def make_trotters():
    vs, fs = [], []
    o = 0
    for grp_ids in (
        [k for k in W if k.startswith(('fore_mc', 'fore_P1', 'fore_P2', 'fore_P3'))],
        [k for k in W if k.startswith(('hind_mt', 'hind_P1', 'hind_P2', 'hind_P3'))],
    ):
        pts = np.vstack([V(k) for k in grp_ids if k in W])
        h = 0.0028; lo = pts.min(0) - 0.016; hi = pts.max(0) + 0.016
        N = np.ceil((hi - lo) / h).astype(int) + 1
        G = np.stack(np.meshgrid(*[lo[i] + h * np.arange(N[i]) for i in range(3)], indexing='ij'), -1).reshape(-1, 3)
        d, _ = cKDTree(pts[::3]).query(G, distance_upper_bound=0.022)
        F = (0.010 - d).reshape(N); F[~np.isfinite(F)] = -0.01
        F = ndi.gaussian_filter(F, 1.0)
        v1, f1 = field_mesh(F, lo, h)
        vs.append(v1); fs.append(f1 + o); o += len(v1)
    v = np.vstack(vs); f = np.vstack(fs)
    uv = np.c_[v[:, 1] - v[:, 1].min(), v[:, 0] - v[:, 0].min()]
    extra('+trotters', "Trotters (pig's feet)", 'Manus et pes', v, f, uv, 0.08 ** 0.72, True)
make_trotters()

# ---------- muscle-to-cut partition (must cover ALL 85 muscles + fatback/jowl/+pigtail/+trotters)
RIB = ('intercostales_ext', 'intercostales_int')
CUTS = {
    'long_collar': [('longissimus', C4.front)],
    'long_rib': [('longissimus', C4.back, C14.front)],
    'long_loin': [('longissimus', C14.back)],
    'spin_collar': [('spinalis', C4.front, NECK.back)],
    'spin_rib': [('spinalis', C4.back)],
    'comp_collar': [('semispinalis_capitis', C4.front, NECK.back)],
    'comp_rib': [('semispinalis_capitis', C4.back)],
    'mult_collar': [('multifidus', C4.front)],
    'mult_rib': [('multifidus', C4.back, C14.front)],
    'mult_loin': [('multifidus', C14.back)],
    'ilio_rib': [('iliocostalis', C14.front)],
    'ilio_loin': [('iliocostalis', C14.back)],
    'psoas': ['psoas_major', 'psoas_minor', 'iliacus'],
    'neck': [('spinalis', NECK.front), ('semispinalis_capitis', NECK.front), ('serratus_cerv', across(0).front)]
        + 'splenius longissimus_cervicis multifidus_cerv longus_colli scalenus omotransversarius cleidooccipitalis cleidomastoideus cleidobrachialis sternomandibularis sternomastoideus rhomboideus_cerv'.split(),
    'supra': ['supraspinatus'],
    'infra': ['infraspinatus'],
    'teres': ['teres_major', 'teres_minor', 'subscapularis'],
    'serratus': [('serratus_cerv', across(0).back), ('serratus_thor', C4.front)],
    'triceps': ['triceps_longum', 'triceps_laterale', 'triceps_mediale', 'deltoideus_acr'],
    'arm': ['biceps_brachii', 'brachialis'],
    'brisket': ['pect_descendens', 'pect_transversus', 'pect_profundus', 'rectus_thoracis'],
    'backribs': [(n, C4.back, C14.front, RIBLINE.front) for n in RIB],
    'spareribs': [('serratus_thor', C4.back, RIBLINE.back)] + [(n, C4.back, C14.front, RIBLINE.back) for n in RIB],
    'belly': ['rectus_abd', 'obliquus_int', 'obliquus_ext', 'transversus_abd'],
    'fatback': ['fatback'],
    'sirloin': ['gluteus_medius', 'gluteus_accessorius', 'gluteus_profundus'],
    'ham_in': ['semimembranosus', 'adductor', 'gracilis', 'pectineus', 'sartorius'],
    'ham_out': ['biceps_femoris'],
    'ham_eye': ['semitendinosus'],
    'ham_knuckle': ['rectus_femoris', 'vastus_lateralis', 'vastus_medialis', 'vastus_intermedius', 'tfl'],
    'hock_f': ['ecr', 'edc', 'ecu', 'fcr', 'fcu', 'fds', 'fdp'],
    'hock_h': ['gastrocnemius', 'soleus_sdf_hind', 'fdp_hind', 'tibialis_cran', 'edl_hind', 'peroneus_longus'],
    'trotters': ['+trotters'],
    'cheek': ['masseter'],
    'jowl': ['jowl'],
    'pigtail': ['+pigtail'],
    'rest': [('serratus_thor', C4.back, RIBLINE.front)]
        + [(n, C4.front) for n in RIB] + [(n, C14.back) for n in RIB]
        + 'rhomboideus_thor quadratus_lumborum temporalis pterygoideus buccinator sacrocaudalis_dors sacrocaudalis_ventr'.split(),
    'cover': 'trapezius_cerv trapezius_thor deltoideus_scap latissimus cutaneus_omobr cutaneus_trunci'.split(),
}

# ---------- bones, cartilage, tendons, organs, hide
SKULL = {'skull', 'mandible', 'hyoid'}
GRP = {}
def grp(id, ids): GRP.setdefault(id, []).extend(ids)

for p in list(W.values()):
    s, i, m = p['system'], p['id'], p['mirror']
    k = 'ribs' if i.startswith(('rib', 'costal', 'scapula')) else 'limb' if m else 'axial'
    if s == 'bone':
        grp('b:skull' if i in SKULL else 'b:' + k, [i])
    elif s == 'cartilage':
        grp('c:' + k, [i])
    elif s == 'tendon':
        grp('t:' + k, [i])
    elif i.startswith(('hoof', 'dewclaw')):
        grp('h:hoof', [i])

for a, b in dict(skin='skin', ear='ear', tail_skin='switch', eyeball='eye').items():
    if a in W:
        grp('h:' + b, [a])

ORG = dict(
    lungs='lung_left_cranial_cr lung_left_cranial_ca lung_left_caudal lung_right_cranial lung_right_middle lung_right_caudal lung_right_accessory',
    heart='heart',
    windpipe='trachea bronchus_sin bronchus_dex bronchus_trachealis larynx',
    gullet='oesophagus',
    tongue='tongue',
    diaphragm='diaphragm',
    stomach='stomach',
    smallint='duodenum jejunum',
    largeint='caecum colon_spiral colon_desc',
    liver='liver',
    gall='gallbladder',
    spleen='spleen',
    kidneys='kidney_left kidney_right',
    bladder='urinary_bladder ureters',
    womb='uterus_vagina ovaries',
    brain='brain spinal_cord',
    arteries='arteries',
    veins='veins',
    mammary='mammary',
)
for k, v in ORG.items():
    grp('o:' + k, [x for x in v.split() if x in W])

HERO = 'longissimus spinalis semispinalis_capitis multifidus iliocostalis psoas_major infraspinatus supraspinatus gluteus_medius biceps_femoris semitendinosus semimembranosus triceps_longum rectus_abd obliquus_ext masseter fatback jowl'.split()
for i, x in dict(dict.fromkeys(HERO, 2.2), arteries=1.8, veins=1.8, skin=1.6, ear=1.5, skull=1.6, mandible=1.4, stomach=1.5, colon_spiral=1.5, liver=1.4).items():
    if i in W:
        W[i]['w'] *= x / XL.WEIGHT.get(i, 1)

used = [i for g in GRP.values() for i in g] + sorted({(x if isinstance(x, str) else x[0]) for c in CUTS.values() for x in c})
missing_used = [i for i in used if i not in W]
assert not missing_used, f'missing in W: {missing_used}'
L = [W[i] for i in dict.fromkeys(used)]
for p in L:
    if p['system'] in ('vessel', 'nerve'):
        p['agg'] = 3
T = dict(zip([p['id'] for p in L], XL.budget(L, FACES)))
R = {i: XL.reduce(W[i], t) for i, t in T.items()}

left = [p['id'] for p in W.values() if p['system'] == 'muscle' and p['id'] not in T]
assert not left, f'unassigned muscles: {left}'

def piece(x):
    if isinstance(x, str):
        return R[x]
    p, hs = R[x[0]], [h for h in x[1:] if h != 'without']
    M = A_ = solid(p)
    assert M.status() == m3.Error.NoError, f'non-manifold {x[0]}: {M.status()}'
    for h in hs:
        M = M.trim_by_plane(*pl(h))
    if 'without' in x:
        hs2 = [(a, d - 2 * KNIFE) for a, d in hs]
        Q = A_
        for h in hs2:
            Q = Q.trim_by_plane(*pl(h))
        M = A_ - Q
    G = M.to_mesh()
    v, f = np.asarray(G.vert_properties)[:, :3].astype(float), np.asarray(G.tri_verts).astype(np.int64)
    if len(f) == 0:
        return None
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    A = np.linalg.norm(n, axis=1); ok = A > 1e-12; f, n = f[ok], n[ok] / A[ok][:, None]
    cap = np.zeros(len(f), bool)
    for a, d in hs:
        cap |= (np.abs(v[f] @ a - d).max(1) < 2e-6) & (np.abs(n @ a) > 0.99)
    c = f[cap]; u, inv = np.unique(c, return_inverse=True)
    nv = np.r_[v, v[u]]; nf = np.r_[f[~cap], inv.reshape(-1, 3) + len(v)]
    _, j = cKDTree(p['v']).query(nv)
    ten = p['ten'][j]; ten[len(v):] = 16
    return dict(p, v=nv, f=nf, uv=p['uv'][j], ten=ten)

def join(id, ps, sys_name, mirror):
    v, f, uv, ten, mus = [], [], [], [], []
    o = t = 0
    for k, p in enumerate(ps):
        if p is None: continue
        v.append(p['v']); f.append(p['f'] + o); o += len(p['v']); t += len(p['f'])
        name = re.sub(r'\s*\(.*\)', '', p['en'])
        latin = re.sub(r'^Mm?\. ', '', p['latin']); latin = latin[0].upper() + latin[1:]
        if 'uv' in p:
            uv.append(p['uv'] + [0, k * 0.731]); ten.append(p['ten'])
        if mus and mus[-1][0] == name: mus[-1][1] = t
        else: mus.append([name, t, latin])
    if not v:
        print('EMPTY', id)
        return None
    q = dict(id=id, system=sys_name, mirror=mirror, v=np.vstack(v), f=np.vstack(f), mus=mus)
    if uv:
        q['uv'] = np.vstack(uv); q['ten'] = np.concatenate(ten); q['uv'] -= q['uv'].min(0)
    return q

OUT = [join('m:' + k, [piece(x) for x in c], 'muscle', k != 'pigtail') for k, c in CUTS.items()]
OUT += [join(k, [R[i] for i in g], '', R[g[0]]['mirror']) for k, g in GRP.items()]
OUT = [q for q in OUT if q]

P, B = XL.encode(OUT, lambda q: dict(id=q['id'], **({'mus': q['mus']} if q['id'][:2] == 'm:' else {})))
z = zlib.compressobj(9, zlib.DEFLATED, -15)
buf = z.compress(B) + z.flush()

def rib_label(i):
    v = V(f'rib{i}')
    y = np.quantile(v[:, 1], 0.45)
    q = v[np.abs(v[:, 1] - y) < 0.01]
    if not len(q): q = v
    return [round(float(x), 3) for x in (q[:, 0].mean(), y, q[:, 2].max())]

# Measure exact coat/peel & camera bounds directly from the packed pig meshes
skin_v = V('skin'); eye_c = V('eyeball').mean(0); cheek_c = V('masseter').mean(0)
coat_meta = {
    'frontX': round(float(V('skull')[:, 0].min() - 0.01), 3),
    'footRear': round(float(V('tibia')[:, 1].min() + 0.03), 3),
    'footFront': round(float(V('radius')[:, 1].min() + 0.03), 3),
    'footSplit': -0.05,
    'tailX': -0.99,
    'tailY': -0.99,
    'cheek': [round(float(cheek_c[0]), 3), round(float(cheek_c[1]), 3), 0.075, 0.025],
    'eye': [round(float(eye_c[0]), 3), round(float(eye_c[1]), 3), round(float(abs(eye_c[2])), 3)],
    'muzzle': [round(float(skin_v[:, 0].max() - 0.075), 3), round(float(skin_v[:, 0].max() - 0.05), 3),
               round(float(skin_v[:, 0].max() - 0.03), 3), round(float(skin_v[:, 0].max() - 0.01), 3)],
    'reach': [round(float(skin_v[:, 0].max()), 3), round(float(np.ptp(skin_v[:, 0])), 3)],
}
cam_meta = {
    'cx': round(float((skin_v[:, 0].min() + skin_v[:, 0].max()) / 2), 3),
    'cyBack': 0.07,
    'cyNorm': -0.02,
    'groundY': round(float(-YSHIFT - 0.001), 3),
    'shW': 1.9, 'shH': 1.0,
    'keepX': 0.62, 'keepY2': 0.14, 'keepZ2': 0.10, 'keepYOff': 0.01,
}

D = dict(
    np=NP, keys=face_keys(),
    st=[round(x, 4) for x in ST],
    canal=[round(x, 4) for x in CANAL],
    ribs={str(i): rib_label(i) for i in range(1, 15)},
    coat=coat_meta, cam=cam_meta,
    raw=len(B), parts=P, buf=base64.b64encode(buf).decode()
)
out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data.json')
s = json.dumps(D, separators=(',', ':'))
open(out_path, 'w').write(s)
print('Wrote', out_path, f'{len(s)/1e6:.2f} MB (geom {len(buf)/1e6:.2f} MB)')
print('Parts:', len(OUT), 'Triangles:', sum(len(q['f']) for q in OUT), 'On screen:', sum(len(q['f']) * (1 + q['mirror']) for q in OUT))
print('Coat meta:', coat_meta)
print('Cam meta:', cam_meta)
