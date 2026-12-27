"""Gör motiven till butiken (motiv.js) och tryckfilerna (tryck/*.png).
Kör:  python3 bygg.py        Kräver node med Playwright."""
import base64, json, subprocess, urllib.request, tarfile, io
from pathlib import Path
import figurer

HERE = Path(__file__).parent
# Tryckytan i pixlar. Byt till måtten på tryckfirmans produktsida innan du laddar upp.
WIDTH, HEIGHT = 2700, 1650

BOTTLES = [  # id, namn på djuret, läte, flaskans färg
    ('chick', 'Pip', 'pip pip!', '#bfe8ff'), ('frog', 'Grodan', 'kvack!', '#fff1a8'),
    ('pig', 'Grisen', 'nöff!', '#c9efd2'), ('elephant', 'Elefanten', 'tuut!', '#ffe0ea'),
    ('lion', 'Lejonet', 'rooar!', '#d6ecff'), ('cow', 'Kon', 'muu!', '#d5f2c4'),
    ('cat', 'Katten', 'mjau!', '#ffd9b0'), ('sheep', 'Fåret', 'bää!', '#dcd3ff'),
]

art = {key: figurer.svg(key, color=True) for key, *_ in BOTTLES}
data = [{'id': k, 'namn': n, 'late': l, 'farg': c, 'svg': art[k]} for k, n, l, c in BOTTLES]
(HERE / 'motiv.js').write_text('const MOTIV = ' + json.dumps(data, ensure_ascii=False) + ';\n', encoding='utf-8')

font = HERE / '.font' / 'baloo.ttf'
if not font.exists():
    url = 'https://registry.npmjs.org/@expo-google-fonts/baloo-2/-/baloo-2-0.4.2.tgz'
    with tarfile.open(fileobj=io.BytesIO(urllib.request.urlopen(url).read())) as t:
        font.parent.mkdir(exist_ok=True)
        font.write_bytes(t.extractfile('package/800ExtraBold/Baloo2_800ExtraBold.ttf').read())
face = base64.b64encode(font.read_bytes()).decode()

out = HERE / 'tryck'
out.mkdir(exist_ok=True)
for key, name, sound, _ in BOTTLES:
    html = f'''<meta charset="utf-8"><style>
@font-face{{font-family:B;src:url(data:font/ttf;base64,{face})}}
html,body{{margin:0;background:transparent}}
body{{width:{WIDTH}px;height:{HEIGHT}px;display:flex;flex-direction:column;align-items:center;justify-content:center;font-family:B;color:#1d1d24}}
svg{{height:{HEIGHT*.7:.0f}px}}
p{{margin:0;font-size:{HEIGHT*.13:.0f}px;line-height:1.2}}
</style>{art[key]}<p>{name} säger {sound}</p>'''
    (out / f'{key}.html').write_text(html, encoding='utf-8')

js = '''const {chromium}=require('playwright'),path=require('path');
(async()=>{const [dir,w,h,...keys]=process.argv.slice(1);const b=await chromium.launch();
const p=await b.newPage({viewport:{width:+w,height:+h}});
for(const k of keys){await p.goto('file://'+path.join(dir,k+'.html'));await p.evaluate(()=>document.fonts.ready);
await p.screenshot({path:path.join(dir,'flaska-'+k+'.png'),omitBackground:true});}
await b.close()})();'''
subprocess.run(['node', '-e', js, str(out.resolve()), str(WIDTH), str(HEIGHT), *[b[0] for b in BOTTLES]], check=True)
for f in out.glob('*.html'):
    f.unlink()
print('Klart:', len(BOTTLES), 'tryckfiler i', out)
