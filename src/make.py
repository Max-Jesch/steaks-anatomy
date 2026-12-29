"""Builds the pages for Cow, Pig and Deer across all languages, plus shared 3D data bundles. Run it inside src/.
Cow: ../index.html and ../<lang>/index.html -> ../assets/cow.js
Pig: ../pig/index.html and ../<lang>/pig/index.html -> ../assets/pig.js
Deer: ../deer/index.html and ../<lang>/deer/index.html -> ../assets/deer.js
Pass animal names as args (e.g. `python3 make.py cow`) to build a subset.
A full build also writes ../offline/steaks-anatomy.html: every animal and language in one file that needs nothing beside it."""
import base64, json, re, os, hashlib, sys
from html import escape
from animal_configs import ANIMALS

site = json.load(open('site.json'))
NAME, URL = site['name'], site['url'].rstrip('/') + '/'
ORDER = ['en', 'de', 'el', 'es', 'fr', 'it']
ANIMAL_ORDER = ['cow', 'pig', 'deer']
page = open('page.html').read()
code = open('decode.js').read()
app = open('app.js').read()
dbg = open('debug.js').read().split('\n', 1)[1]

def flat(d, p=''):
    for k, v in (d.items() if isinstance(d, dict) else enumerate(d)):
        if isinstance(v, (dict, list)):
            yield from flat(v, f'{p}{k}.')
        elif isinstance(v, str):
            yield f'{p}{k}', v

marks = lambda t: sorted(re.findall(r'\{\d\}|\{\{\w+\}\}|</?[a-z]+', t))
ids_in = lambda f: re.findall(r"^\{id:'([\w-]+)'", open(f).read(), re.M)
org_count = lambda f: len(re.findall(r"^[a-z]+:\[", open(f).read(), re.M))
grp_count = lambda f, var: len(re.findall(r"'[^']+'", re.search(rf"const {var}=\[([^\]]+)\]", open(f).read())[1]))

def animal_paths(aid):
    base = '' if aid == 'cow' else f'{aid}/'
    return {
        'cuts': base + 'cuts.js',
        'organs': base + 'organs.js',
        'europe': base + 'europe.js',
        'data': base + 'data.json',
        'lang': base + 'lang/',
    }

def rel_href(from_lang, from_animal, to_lang, to_animal):
    depth = (0 if from_lang == 'en' else 1) + (0 if from_animal == 'cow' else 1)
    up = '../' * depth
    parts = []
    if to_lang != 'en':
        parts.append(to_lang)
    if to_animal != 'cow':
        parts.append(to_animal)
    return (up + '/'.join(parts) + ('/' if parts else '')) or './'

def out_dir(lang, aid):
    parts = []
    if lang != 'en':
        parts.append(lang)
    if aid != 'cow':
        parts.append(aid)
    return '../' + ('/'.join(parts) + '/' if parts else '')

def url_for(lang, aid):
    parts = []
    if lang != 'en':
        parts.append(lang)
    if aid != 'cow':
        parts.append(aid)
    return URL + ('/'.join(parts) + '/' if parts else '')

def slim(t, aid, cuts):
    # one page of the single file. Everything it shares with other pages becomes a @@mark@@
    t = re.sub(r'<link rel="(?:canonical|alternate)"[^>]*>\n|<meta (?:property="og|name="twitter)[^>]*>\n', '', t)
    t = re.sub(r'(?:\.\./)*assets/([\w-]+)\.(?:woff2|png)', lambda m: '@@' + m[1].replace('-', '_') + '@@', t)
    t = re.sub(r'<a href="[^"]*" (data-a=)', r'<a href="#" \1', t)
    t, n = re.subn(r'<script src="[^"]*three\.min\.js"></script>\n<script src="[^"]*"></script>\n<script>\n(.*)</script>',
                   lambda m: f'<script>@@three@@</script>\n<script>@@data_{aid}@@</script>\n<script>\n(function(){{\n{m[1]}}})();\n</script>', t, flags=re.S)
    assert n == 1
    for mark, text in ((f'cuts_{aid}', cuts), ('code', code), ('app', app.replace('/*DEBUG*/', ''))):
        assert t.count(text) == 1, mark
        t = t.replace(text, f'@@{mark}@@')
    left = re.findall(r'(?:src|href)="(?!https?:|#|@@|\.\.?/|data:)[^"]{0,60}|url\((?!@@|"data:|#)[^)]{0,60}|(?:\.\./|"|\()assets/[^"\')]{0,60}', t)
    assert not left, (aid, left)
    return t

ONE = {}  # texts shared by the pages of the single file
PAGES = {}

def build_animal(aid):
    cfg = json.loads(json.dumps(ANIMALS[aid]))
    P = animal_paths(aid)
    if not os.path.exists(P['data']):
        print(f'[{aid}] skipping: {P["data"]} not generated yet')
        return
    # Allow data.json to supply measured coat/cam overrides (exact peel/ground bounds from the 3D model!)
    raw_json = open(P['data']).read()
    dmeta = json.loads(raw_json)
    if 'coat' in dmeta:
        cfg['coat'].update(dmeta['coat'])
    if 'cam' in dmeta:
        cfg['cam'].update(dmeta['cam'])

    LANG = {k: json.load(open(f'{P["lang"]}{k}.json')) for k in ORDER}
    # ---------- strict validation per language
    base = dict(flat({k: LANG['en'][k] for k in ('page', 'ui', 'in', 'lands', 'tok', 'animals')}))
    bad = []
    n_org = org_count(P['organs'])
    n_grp = grp_count(P['cuts'], 'GROUPS')
    n_degrp = grp_count(P['europe'], 'DE_GROUPS')
    us_ids = ids_in(P['cuts'])
    de_ids = ids_in(P['europe'])
    for k in ORDER[1:]:
        L = LANG[k]
        mine = dict(flat({q: L[q] for q in ('page', 'ui', 'in', 'lands', 'tok', 'animals')}))
        bad += [f'{aid}/{k}: missing {x}' for x in base if not mine.get(x)]
        bad += [f'{aid}/{k}: unknown {x}' for x in mine if x not in base]
        bad += [f'{aid}/{k}: marks differ in {x}' for x in base if x in mine and marks(base[x]) != marks(mine[x])]
        bad += [f'{aid}/{k}: cut {c}' for c in us_ids if [len(t) > 5 for t in L['cuts'].get(c, [])] != [True] * 4 or not L['eu'].get(c)]
        bad += [f'{aid}/{k}: German cut {c}' for c in L['decuts'] if c not in de_ids]
        bad += [f'{aid}/{k}: {n} ({len(L[n])} != {q})' for n, q in (('face', 7), ('organs', n_org), ('groups', n_grp), ('degroups', n_degrp)) if len(L[n]) != q]
    if bad:
        sys.exit('\n'.join(bad))

    data = 'window.COW_DATA=' + raw_json + ';\n'
    V = hashlib.sha256(data.encode()).hexdigest()[:8]
    open(f'../assets/{cfg["asset"]}', 'w').write(data)
    cuts = open(P['cuts']).read() + open(P['organs']).read() + open(P['europe']).read()
    js = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')

    def render(k, debug=''):
        L = LANG[k]
        depth = (0 if k == 'en' else 1) + (0 if aid == 'cow' else 1)
        root = '../' * depth
        p = {a: b.replace('{{NAME}}', NAME) for a, b in L['page'].items()}
        if aid == 'cow':
            img = 'preview.jpg' if k == 'en' else f'preview-{k}.jpg'
        else:
            img = f'preview-{aid}.jpg' if k == 'en' else f'preview-{aid}-{k}.jpg'
            if not os.path.exists(f'../assets/{img}'):
                img = 'preview.jpg' if k == 'en' else f'preview-{k}.jpg'
        q = lambda t: escape(p[t])
        p['s_scans'] = p['s_scans'].replace('{{CCBY}}', '<a href="https://creativecommons.org/licenses/by/4.0/">CC BY</a>')
        alt = ''.join(f'<link rel="alternate" hreflang="{h}" href="{url_for(h, aid)}">\n' for h in ORDER) + f'<link rel="alternate" hreflang="x-default" href="{url_for("en", aid)}">'
        head = f'''<!doctype html>
<html lang="{k}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{q('title')}</title>
<meta name="description" content="{q('description')}">
<link rel="canonical" href="{url_for(k, aid)}">
{alt}
<link rel="icon" type="image/png" href="{root}assets/icon.png">
<link rel="apple-touch-icon" href="{root}assets/icon.png">
<meta name="theme-color" content="#dfe6ec" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#10161d" media="(prefers-color-scheme: dark)">
<meta property="og:type" content="website">
<meta property="og:locale" content="{L.get('locale', 'en_US')}">
<meta property="og:site_name" content="{escape(NAME)}">
<meta property="og:title" content="{q('title')}">
<meta property="og:description" content="{q('description')}">
<meta property="og:url" content="{url_for(k, aid)}">
<meta property="og:image" content="{URL}assets/{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{q('alt')}">
<meta name="twitter:card" content="summary_large_image">
<style>:root{{color-scheme:light}}[hidden]{{display:none!important}}</style>
'''
        anim_links = []
        for a2 in ANIMAL_ORDER:
            href = rel_href(k, aid, k, a2)
            cur = ' aria-current="page"' if a2 == aid else ''
            anim_links.append(f'<a href="{href}" data-a="{a2}"{cur}>{escape(L["animals"][a2])}</a>')
        sources_html = ', '.join(f'<a href="{u}">{p[key]}</a>' for u, key in cfg['sources'])
        p.update(
            NAME=escape(NAME), ROOT=root, V=V, ASSET=cfg['asset'],
            G=str(L['g']), G2=str(L['g'] - 6),
            SMIN=str(cfg['sMin']), SMAX=str(cfg['sMax']), SVAL=str(cfg['sDef']),
            LANGS=''.join(f'<option value="{h}" lang="{h}"{" selected" if h == k else ""}>{LANG[h]["own"]}</option>' for h in ORDER),
            ANIMALS=''.join(anim_links),
            SOURCES_HTML=sources_html,
            SCAN_ANCHOR=cfg['scanAnchor'],
        )
        body = re.sub(r'\{\{(\w+)\}\}', lambda m: p[m[1]], page).replace('</style>\n', '</style>\n</head>\n<body>\n', 1)
        runtime_cfg = {kk: vv for kk, vv in cfg.items() if kk not in ('sources', 'scanAnchor', 'asset')}
        for a_, b_ in (
            ('/*L*/', js({a: b for a, b in L.items() if a not in ('page', 'own', 'suggest', 'locale', 'animals')})),
            ('/*LANGS*/', js({h: LANG[h]['suggest'] for h in ORDER})),
            ('/*ANIMAL*/', js(runtime_cfg)),
            ('/*CUTS*/', cuts),
            ('/*DECODE*/', code),
            ('/*APP*/', app),
        ):
            body = body.replace(a_, b_, 1)
        return head + body.replace('/*DEBUG*/', debug) + '\n</body>\n</html>\n'

    ONE[f'data_{aid}'], ONE[f'cuts_{aid}'] = data, cuts
    for k in ORDER:
        d = out_dir(k, aid)
        os.makedirs(d, exist_ok=True)
        t = render(k)
        open(d + 'index.html', 'w').write(t)
        PAGES[f'{aid}-{k}'] = slim(t, aid, cuts)
        open(d + 'debug.html', 'w').write(render(k, dbg))
        print(d + 'index.html', round(len(t.encode()) / 1e3), 'KB')
    print(f'assets/{cfg["asset"]}', round(len(data) / 1e6, 2), 'MB')

targets = sys.argv[1:] or ANIMAL_ORDER
for aid in targets:
    build_animal(aid)

def build_onefile():
    b64 = lambda f: base64.b64encode(open('../assets/' + f, 'rb').read()).decode()
    for f in os.listdir('../assets'):
        if f.endswith('.woff2'):
            ONE[f[:-6].replace('-', '_')] = 'data:font/woff2;base64,' + b64(f)
    ONE.update(icon='data:image/png;base64,' + b64('icon.png'), three=open('../assets/three.min.js').read(), code=code, app=app.replace('/*DEBUG*/', ''))
    used = {m for t in PAGES.values() for m in re.findall(r'@@(\w+)@@', t)}
    assert used <= set(ONE), used - set(ONE)
    # "<" is written as \\u003c, so no text inside can end the script early
    js = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    texts = [open(f).read().strip() for f in ('../LICENSE', '../assets/cow-LICENSE.txt', '../assets/pig-LICENSE.txt', '../assets/deer-LICENSE.txt', '../assets/three-LICENSE.txt', '../assets/SofiaSans-OFL.txt')]
    licences = ('\n\n' + '=' * 79 + '\n\n').join(texts).replace('</', '< /')
    out = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{escape(NAME)}</title>
</head>
<body>
<script type="text/plain">{licences}</script>
<script>
(function(){{
const X={js({k: ONE[k] for k in sorted(used)})};
const P={js(PAGES)};
const get=(s,k)=>{{try{{return window[s].getItem(k)}}catch(e){{return null}}}};
window.ONEFILE=(a,l,hash)=>{{
  const k=a+'-'+l,t=P[k].replace(/@@(\\w+)@@/g,(m,n)=>X[n]);
  try{{sessionStorage.setItem('page',k)}}catch(e){{}}
  try{{history.replaceState(null,'',hash||location.pathname+location.search)}}catch(e){{}}
  document.open();document.write(t);document.close();scrollTo(0,0)}};
const ask=location.search.slice(1),k=[ask,get('sessionStorage','page'),'cow-'+get('localStorage','lang')].find(x=>P[x])||'cow-en';
addEventListener('load',()=>setTimeout(()=>ONEFILE(...k.split('-'),location.hash)));
}})();
</script>
</body>
</html>
'''
    os.makedirs('../offline', exist_ok=True)
    open('../offline/steaks-anatomy.html', 'w').write(out)
    print('../offline/steaks-anatomy.html', round(len(out.encode()) / 1e6, 2), 'MB, all animals and languages')

if len(PAGES) == len(ANIMAL_ORDER) * len(ORDER):
    build_onefile()
