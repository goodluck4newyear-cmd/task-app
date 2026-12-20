"""Builds personal/ and work/ from template.html. Run: python3 build.py"""
import json, os
from PIL import Image, ImageDraw

APPS = {
    'personal': dict(TITLE='タスク管理', SHORT='タスク', PREFIX='', LSKEY='tc-lite-v1', FILEPREFIX='tasks-personal', CLOUDFILE='personal.json',
        COLORS='--cur:light-dark(#bcd8f2,#1f3d5c);--curink:light-dark(#1d3f66,#d6e8fb);--acc:#3d8bd9;--runbg:light-dark(#eef6fd,#13212f);--runrow:light-dark(#f1f7fd,#14202c);',
        icon=(61, 139, 217)),
    'work': dict(TITLE='仕事用タスク管理', SHORT='仕事タスク', PREFIX='仕事｜', LSKEY='tc-lite-work-v1', FILEPREFIX='tasks-work', CLOUDFILE='work.json',
        COLORS='--cur:light-dark(#c4e6c8,#1f4a28);--curink:light-dark(#1f5229,#d7f2db);--acc:#3fa553;--runbg:light-dark(#eef8ef,#13261a);--runrow:light-dark(#f2faf3,#14241a);',
        icon=(63, 165, 83)),
}
VERSION = open('VERSION').read().strip()
tpl = open('template.html', encoding='utf-8').read()

def icon(size, rgb, path):
    s = 4  # draw large, then shrink for smooth edges
    im = Image.new('RGB', (size * s, size * s), rgb)
    d = ImageDraw.Draw(im)
    w = size * s
    pts = [(w * .27, w * .52), (w * .43, w * .68), (w * .75, w * .34)]
    d.line(pts, fill='white', width=int(w * .1), joint='curve')
    for x, y in (pts[0], pts[2]):
        r = w * .05; d.ellipse((x - r, y - r, x + r, y + r), fill='white')
    im.resize((size, size), Image.LANCZOS).save(path)

for name, c in APPS.items():
    os.makedirs(name, exist_ok=True)
    html = tpl
    for k, v in c.items():
        if k != 'icon': html = html.replace('{{' + k + '}}', v)
    assert '{{' not in html, name
    open(f'{name}/index.html', 'w', encoding='utf-8').write(html)
    for sz in (180, 192, 512): icon(sz, c['icon'], f'{name}/icon-{sz}.png')
    json.dump({'name': c['TITLE'], 'short_name': c['SHORT'], 'start_url': './', 'scope': './', 'display': 'standalone',
               'background_color': '#ffffff', 'theme_color': '#2f2f33', 'lang': 'ja',
               'icons': [{'src': 'icon-192.png', 'sizes': '192x192', 'type': 'image/png'}, {'src': 'icon-512.png', 'sizes': '512x512', 'type': 'image/png'}]},
              open(f'{name}/manifest.webmanifest', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(f'{name}/sw.js', 'w').write(open('sw-template.js').read().replace('{{CACHE}}', f'{name}-{VERSION}'))
print('built', VERSION)
