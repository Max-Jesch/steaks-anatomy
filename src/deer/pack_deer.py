"""Packs ~/Projects/deer-anatomy/out/final into src/deer/data.json for Steak's Anatomy.
Run with the model venv:
  ../../cow-anatomy/tools/venv/bin/python deer/pack_deer.py ../../deer-anatomy
"""
import numpy as np, json, sys, re, zlib, base64, os
from scipy.spatial import cKDTree
import manifold3d as m3

ROOT = os.path.abspath(sys.argv[1])
sys.path.insert(0, __import__('os').path.expanduser('~/Projects/cow-anatomy/pipeline'))
import export_light as XL
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from keys import face_keys, NP

FACES = int(sys.argv[2]) if len(sys.argv) > 2 else 245000
YSHIFT = 0.72
W = {p['id']: p for p in XL.load(ROOT + '/out/final')}
for p in W.values():
    p['v'] = p['v'].astype(float) - [0, YSHIFT, 0]
V = lambda n: W[n]['v']

# ---------- spine stations: 0=C7, 1..13=T1..T13, 14..19=L1..L6, 20=S1
def body_x(n):
    v = V(n)
    return float(v[v[:, 1] < v[:, 1].min() + 0.04][:, 0].mean())

def rib_x(i):
    v = V(f'rib{i}')
    q = v[v[:, 1] > v[:, 1].max() - 0.05]
    return float(q[:, 0].mean()) if len(q) else float(v[:, 0].mean())

ST = [body_x('C7')] + [(body_x(f'T{i}') + rib_x(i)) / 2 for i in range(1, 14)] + [body_x(f'L{i}') for i in range(1, 7)]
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
KNIFE = 0.0007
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

C5 = across(5.5)    # Front rack / main venison rack border (between ribs 5 & 6)
C12 = across(12.5)  # Rack / loin border (between ribs 12 & 13)
NECK = across(0.4)
RIBLINE = line((st(6), canal(6) - 0.145), (st(12), canal(12) - 0.145))

def pl(h): return tuple(float(x) for x in h[0]), float(h[1])
def solid(p): return m3.Manifold(m3.Mesh(p['v'].astype(np.float32), p['f'].astype(np.uint32)))

# ---------- muscle-to-cut partition (must cover ALL 116 muscles)
RIB = ('intercostales_ext', 'intercostales_int')
CUTS = {
    'long_chuck': [('longissimus', C5.front)],
    'long_rib': [('longissimus', C5.back, C12.front)],
    'long_loin': [('longissimus', C12.back)],
    'spin_chuck': [('spinalis', C5.front, NECK.back)],
    'spin_rib': [('spinalis', C5.back)],
    'comp_chuck': [('semispinalis_capitis', C5.front, NECK.back)],
    'comp_rib': [('semispinalis_capitis', C5.back)],
    'mult_chuck': [('multifidus', C5.front)],
    'mult_rib': [('multifidus', C5.back, C12.front)],
    'mult_loin': [('multifidus', C12.back)],
    'ilio_chuck': [('iliocostalis', C5.front)],
    'ilio_rib': [('iliocostalis', C5.back, C12.front)],
    'ilio_loin': [('iliocostalis', C12.back)],
    'psoas': ['psoas_major', 'psoas_minor', 'iliacus'],
    'neck': [('spinalis', NECK.front), ('semispinalis_capitis', NECK.front), ('serratus_cerv', across(0).front)]
        + 'splenius longissimus_capitis longissimus_cervicis multifidus_cerv obliquus_caudalis obliquus_cranialis rectus_capitis_dorsalis intertransversarii longus_colli longus_capitis scalenus sternohyoideus sternomandibularis sternomastoideus cleidooccipitalis cleidomastoideus cleidobrachialis omotransversarius rhomboideus_cerv'.split(),
    'supra': ['supraspinatus'],
    'infra': ['infraspinatus'],
    'teres': ['teres_major', 'teres_minor', 'subscapularis'],
    'triceps': 'triceps_longum triceps_laterale triceps_mediale anconeus tfa deltoideus_acr'.split(),
    'arm': 'biceps_brachii brachialis coracobrachialis'.split(),
    'serratus': [('serratus_cerv', across(0).back), ('serratus_thor', C5.front)],
    'brisket': ['pect_descendens', 'pect_transversus', 'pect_profundus', 'rectus_thoracis'],
    'backribs': [(n, C5.back, C12.front, RIBLINE.front) for n in RIB],
    'ribs': [('serratus_thor', C5.back, RIBLINE.back)] + [(n, C5.back, C12.front, RIBLINE.back) for n in RIB] + [(n, C12.back) for n in RIB],
    'flank': ['rectus_abd', 'obliquus_int'],
    'sirloin': ['gluteus_medius', 'gluteus_accessorius', 'gluteus_profundus'],
    'top_round': ['semimembranosus', 'adductor', 'gracilis', 'pectineus', 'sartorius'],
    'bicep_f': ['biceps_femoris'],
    'eye_round': ['semitendinosus'],
    'knuckle': ['rectus_femoris', 'vastus_lateralis', 'vastus_medialis', 'vastus_intermedius', 'tfl'],
    'shank_f': 'ecr edc edl_fore ecu apl fcr fcu fds fdp'.split(),
    'shank_h': 'gastroc_lat gastroc_med sdf_hind fdp_lat fdp_med tibialis_caudalis popliteus peroneus_tertius edl_hind tibialis_cranialis peroneus_longus edl_lat_hind'.split(),
    'cheek': ['masseter'],
    'rest': [('serratus_thor', C5.back, RIBLINE.front)]
        + [(n, C5.front) for n in RIB]
        + 'subclavius rhomboideus_thor serratus_dors_cran serratus_dors_caud quadratus_lumborum obturator_ext obturator_int quadratus_femoris gemelli coccygeus levator_ani temporalis pterygoideus buccinator levator_nasolabialis levator_labii zygomaticus depressor_labii digastricus mylohyoideus geniohyoideus sacrocaudalis_dors sacrocaudalis_ventr'.split(),
    'cover': 'trapezius_cerv trapezius_thor deltoideus_scap latissimus obliquus_ext'.split(),
}

# ---------- bones, cartilage, tendons, organs, hide
SKULL = {'skull', 'mandible', 'hyoid'}
GRP = {}
def grp(id, ids): GRP.setdefault(id, []).extend(ids)

for p in list(W.values()):
    s, i, m = p['system'], p['id'], p['mirror']
    k = 'ribs' if i.startswith(('rib', 'costal', 'scapula')) else 'limb' if m else 'axial'
    if s == 'bone':
        if i == 'antlers':
            grp('b:antlers', [i])
        else:
            grp('b:skull' if i in SKULL else 'b:' + k, [i])
    elif s == 'cartilage':
        grp('c:' + k, [i])
    elif s == 'tendon':
        grp('t:' + k, [i])
    elif i.startswith(('hoof', 'dewclaw')):
        grp('h:hoof', [i])

for a, b in dict(skin='skin', ear='ear', tail='switch', eyeball='eye').items():
    if a in W:
        grp('h:' + b, [a])

# NOTE: Deer has NO gallbladder!
ORG = dict(
    lungs='lung_left_cranial_cr lung_left_cranial_ca lung_left_caudal lung_right_cranial_cr lung_right_cranial_ca lung_right_middle lung_right_caudal',
    heart='heart',
    windpipe='trachea bronchus_sin bronchus_dex bronchus_trachealis larynx',
    gullet='oesophagus',
    tongue='tongue',
    diaphragm='diaphragm',
    rumen='rumen',
    reticulum='reticulum',
    omasum='omasum',
    abomasum='abomasum',
    smallint='duodenum jejunum',
    largeint='caecum colon_spiral colon_desc',
    liver='liver',
    spleen='spleen',
    kidneys='kidney_left kidney_right',
    bladder='urinary_bladder ureters',
    testes='testes',
    brain='brain spinal_cord',
    arteries='arteries',
    veins='veins',
)
for k, v in ORG.items():
    grp('o:' + k, [x for x in v.split() if x in W])

HERO = 'longissimus spinalis semispinalis_capitis multifidus iliocostalis psoas_major infraspinatus supraspinatus teres_major gluteus_medius biceps_femoris tfl semitendinosus semimembranosus triceps_longum masseter'.split()
for i, x in dict(dict.fromkeys(HERO, 2.2), arteries=1.8, veins=1.8, skin=1.6, ear=1.5, skull=1.8, mandible=1.4, antlers=2.2, heart=1.5).items():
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

OUT = [join('m:' + k, [piece(x) for x in c], 'muscle', True) for k, c in CUTS.items()]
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

skin_v = V('skin'); eye_c = V('eyeball').mean(0); cheek_c = V('masseter').mean(0)
coat_meta = {
    'frontX': round(float(V('skull')[:, 0].min() - 0.015), 3),
    'footRear': round(float(V('tibia')[:, 1].min() - 0.02), 3),
    'footFront': round(float(V('radius_ulna')[:, 1].min() - 0.02), 3),
    'footSplit': -0.1,
    'tailX': -1.25,   # tail is separate h:switch, so peel whole rump skin cleanly!
    'tailY': -1.25,
    'cheek': [round(float(cheek_c[0]), 3), round(float(cheek_c[1]), 3), 0.085, 0.025],
    'eye': [round(float(eye_c[0]), 3), round(float(eye_c[1]), 3), round(float(abs(eye_c[2])), 3)],
    'muzzle': [round(float(skin_v[:, 0].max() - 0.14), 3), round(float(skin_v[:, 0].max() - 0.10), 3),
               round(float(skin_v[:, 0].max() - 0.06), 3), round(float(skin_v[:, 0].max() - 0.02), 3)],
    'reach': [round(float(skin_v[:, 0].max()), 3), round(float(np.ptp(skin_v[:, 0])), 3)],
}
cam_meta = {
    'cx': round(float((skin_v[:, 0].min() + skin_v[:, 0].max()) / 2), 3),
    'cyBack': 0.25,
    'cyNorm': 0.18,
    'groundY': round(float(-YSHIFT - 0.001), 3),
    'shW': 3.0, 'shH': 1.5,
    'keepX': 0.90, 'keepY2': 0.36, 'keepZ2': 0.20, 'keepYOff': 0.10,
}

D = dict(
    np=NP, keys=face_keys(),
    st=[round(x, 4) for x in ST],
    canal=[round(x, 4) for x in CANAL],
    ribs={str(i): rib_label(i) for i in range(1, 14)},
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
