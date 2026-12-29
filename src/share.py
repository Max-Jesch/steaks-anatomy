"""Share pictures for Cow, Pig and Deer across languages: ../assets/preview*.jpg.
Run inside src/ after make.py. Usage: python3 share.py [cow|pig|deer ...]"""
import json, os, subprocess, sys, tempfile
from PIL import Image

CSS = '<style>.app{grid-template-columns:760px 440px!important}.lang,.picker,.tools,.tip,.tray>*:not(header):not(#steak),#steak>*:not(.face),#de{display:none!important}.brand{margin:44px 0 0 44px!important}.face{max-height:none!important}.brand h1{font-size:88px!important}.brand p{font-size:26px!important;max-width:none!important;margin-top:14px!important;color:var(--ink)!important}.tray{justify-content:center;gap:26px!important}.name{font-size:76px!important}</style></head>'
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
LANGS = ['en', 'de', 'el', 'es', 'fr', 'it']
SHOTS = {
    'cow': '?th=light&az=36&el=16&d=5.3&ox=85&tx=.17&ty=.24#t-bone',
    'pig': '?th=light&az=36&el=16&d=3.4&ox=15&tx=.04&ty=.16&bone=1#loin-chop',
    'deer': '?th=light&az=36&el=15&d=4.6&ox=15&tx=.08&ty=.32&bone=1#venison-rack',
}

animals = sys.argv[1:] or ['cow', 'pig', 'deer']
for aid in animals:
    base_lang = 'lang' if aid == 'cow' else f'{aid}/lang'
    for k in LANGS:
        parts = ([k] if k != 'en' else []) + ([aid] if aid != 'cow' else [])
        d = os.path.abspath('../' + '/'.join(parts))
        p = json.load(open(f'{base_lang}/{k}.json'))['page']
        t = open(d + '/debug.html').read()
        assert t.count(p['intro']) == 1, f'{aid}/{k}'
        open(d + '/debug_share.html', 'w').write(t.replace('</head>', CSS, 1).replace(p['intro'], p['slogan']))
        with tempfile.TemporaryDirectory() as q:
            subprocess.run([CHROME, '--headless=new', '--user-data-dir=' + q, '--use-angle=metal',
                            '--hide-scrollbars', '--allow-file-access-from-files', '--force-device-scale-factor=2',
                            '--window-size=1200,630', '--virtual-time-budget=7000',
                            f'--screenshot={q}/s.png', f'file://{d}/debug_share.html{SHOTS[aid]}'],
                           stderr=subprocess.DEVNULL)
            if aid == 'cow':
                out = '../assets/preview.jpg' if k == 'en' else f'../assets/preview-{k}.jpg'
            else:
                out = f'../assets/preview-{aid}.jpg' if k == 'en' else f'../assets/preview-{aid}-{k}.jpg'
            Image.open(q + '/s.png').convert('RGB').resize((1200, 630), 1).save(out, quality=88, optimize=True)
            print(out, os.path.getsize(out) // 1000, 'KB')
        os.remove(d + '/debug_share.html')
