"""Convert the Design canvas artboard (.dc.html) into a standalone page driven by petite-vue."""
import json, re, sys

src = open(sys.argv[1], encoding='utf-8').read()
out_path = sys.argv[2]
assets = json.load(open(sys.argv[3]))

for bid, name in assets.items():
    src = src.replace('/_blob/' + bid, 'assets/' + name)
assert '/_blob/' not in src, re.findall(r'/_blob/\w+', src)

helmet = re.search(r'<helmet>(.*?)</helmet>', src, re.S).group(1)
tpl = re.search(r'</helmet>(.*?)</x-dc>', src, re.S).group(1).strip()
script = re.search(r'<script type="text/x-dc"[^>]*>(.*?)</script>', src, re.S).group(1)
props = json.loads(re.search(r"data-props='(.*?)'", src).group(1))

exec(open(sys.argv[4]).read()) if len(sys.argv) > 4 else None
# --- template ---
tpl = re.sub(r'\s*hint-placeholder-(val|count)="[^"]*"', '', tpl)
# bars live inside <svg>, where <template> would not work: put v-for on the <rect>
tpl = re.sub(r'<sc-for list="\{\{bars\}\}" as="b">(<rect )', r'<rect v-for="b in bars" ', tpl)
tpl = tpl.replace('<rect v-for="b in bars" <rect ', '<rect v-for="b in bars" ')
tpl = re.sub(r'(<rect v-for="b in bars"[^>]*></rect>)</sc-for>', r'\1', tpl)
tpl = re.sub(r'<sc-for list="\{\{\s*([^}]+?)\s*\}\}" as="(\w+)">', r'<template v-for="\2 in \1">', tpl)
tpl = tpl.replace('</sc-for>', '</template>')
tpl = re.sub(r'<sc-if value="\{\{\s*([^}]+?)\s*\}\}">', r'<template v-if="\1">', tpl)
tpl = tpl.replace('</sc-if>', '</template>')
assert 'sc-' not in tpl

HOLE = re.compile(r'\{\{\s*(.*?)\s*\}\}')

def conv_attr(m):
    name, val = m.group(1), m.group(2)
    if '{{' not in val:
        return m.group(0)
    if name.lower().startswith('on'):
        expr = HOLE.fullmatch(val).group(1)
        return f'@{name[2:].lower()}="{expr}"'
    full = HOLE.fullmatch(val)
    if full:
        return f':{name}="{full.group(1)}"'
    lit = HOLE.sub(lambda h: '${' + h.group(1) + '}', val.replace('`', '\\`'))
    return f':{name}="`{lit}`"'

def conv_tag(m):
    return re.sub(r'([A-Za-z_:][-\w:.]*)="([^"]*)"', conv_attr, m.group(0))

tpl = re.sub(r'<[A-Za-z][^<>]*>', conv_tag, tpl)

page = f'''<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Vlad &amp; Zoe — Концерт</title>
<meta name="description" content="Приглашаем вас на концерт и вечер талантов. Июль 2027, Академгородок.">
<meta property="og:title" content="Vlad &amp; Zoe — приглашаем на концерт">
<meta property="og:description" content="Камерный концерт для своих. Июль 2027, Академгородок.">
<meta property="og:image" content="assets/og.jpg">
<meta name="theme-color" content="#3a050c">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
{helmet.strip()}
<style>[v-cloak]{{display:none}}</style>
<script src="config.js"></script>
</head>
<body>
<div id="app" v-cloak>
{tpl}
</div>
<audio id="music" src="assets/music.mp3" preload="metadata" loop></audio>
<script src="assets/petite-vue.js"></script>
<script src="app.js"></script>\n<script src="assets/anim.js"></script>
<script>
class DCLogic {{
  constructor(p) {{ this.props = p || {{}}; this.state = {{}}; }}
  setState(patch) {{ Object.assign(this.state, typeof patch === 'function' ? patch(this.state) : patch); window.__dcBump(); }}
}}
{script.strip()}
(function () {{
  const comp = new Component({json.dumps({k: v.get('default') for k, v in props.items() if not k.startswith('$')}, ensure_ascii=False)});
  const root = PetiteVue.reactive({{ ver: 0 }});
  window.__dcBump = () => {{ root.ver++; }};
  let cache = null, cacheVer = -1;
  const get = () => {{ const v = root.ver; if (cacheVer !== v) {{ cache = comp.renderVals(); cacheVer = v; }} return cache; }};
  const app = {{}};
  Object.keys(comp.renderVals()).forEach(k => Object.defineProperty(app, k, {{ enumerable: true, get() {{ return get()[k]; }}, set() {{}} }}));
  PetiteVue.createApp(app).mount('#app');
  if (comp.componentDidMount) comp.componentDidMount();
}})();
</script>
</body>
</html>
'''
open(out_path, 'w', encoding='utf-8').write(page)
print('ok', len(page))
