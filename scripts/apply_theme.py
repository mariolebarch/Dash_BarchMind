"""Aplica o tema corporativo (src/theme/pro.css) nos templates de src/ e
regenera as páginas publicadas da raiz preservando o bundle já embutido.

Uso:  python scripts/apply_theme.py

Idempotente: pode rodar quantas vezes quiser. Só mexe em apresentação
(CSS, fontes, marca no cabeçalho e literais de cor); nenhuma regra de
cálculo dos painéis é alterada.
"""
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PANELS = ["efetivo", "improdutividades", "saude-os"]
PLACEHOLDER = "__DATA_JSON__"

FONTS_RE = re.compile(r'<link href="https://fonts\.googleapis\.com/css2\?[^"]*" rel="stylesheet">')
FONTS = ('<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:ital,wght@0,400;0,500;0,600;0,700;1,400'
         '&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">')

BRAND = (
    '<a class="pro-brand" href="index.html" title="BarchMind — início">'
    '<svg class="pro-brand-mark" viewBox="0 0 32 32" aria-hidden="true">'
    '<rect width="32" height="32" rx="6" fill="#ffffff"/>'
    '<rect x="7" y="16" width="4.5" height="9" rx="1" fill="#0f2640"/>'
    '<rect x="13.75" y="11" width="4.5" height="14" rx="1" fill="#0f2640"/>'
    '<rect x="20.5" y="6" width="4.5" height="19" rx="1" fill="#c25b14"/>'
    '</svg>'
    '<span class="pro-brand-text"><b>BarchMind</b><small>Engenharia e Construção</small></span>'
    '</a>'
)
BRAND_RE = re.compile(r'(<div class="masthead-brand">)(.*?)(\s*<div class="masthead-title">)', re.S)

# Literais de cor no JS (Saúde das OS's): mesmas cores, outra paleta.
JS_COLOR_SWAPS = {
    "saude-os": [
        ("{match:'ALFA', glow:'#ff6b1a', cls:'bm-c-alfa'}", "{match:'ALFA', glow:'#c9732d', cls:'bm-c-alfa'}"),
        ("{match:'BETA', glow:'#3a86ff', cls:'bm-c-beta'}", "{match:'BETA', glow:'#3c6fa5', cls:'bm-c-beta'}"),
        ("{match:'GAMA', glow:'#2ec4b6', cls:'bm-c-gama'}", "{match:'GAMA', glow:'#4a8a7c', cls:'bm-c-gama'}"),
        ("{from:0, to:.2, color:'#3a86ff'}", "{from:0, to:.2, color:'#d5dce5'}"),
        ("{from:.2, to:.4, color:'#2ec4b6'}", "{from:.2, to:.4, color:'#bfc9d6'}"),
        ("{from:.4, to:.6, color:'#ffc300'}", "{from:.4, to:.6, color:'#a5b3c4'}"),
        ("{from:.6, to:.8, color:'#ff6b1a'}", "{from:.6, to:.8, color:'#d9a441'}"),
        ("{from:.8, to:1, color:'#e63946'}", "{from:.8, to:1, color:'#c8483b'}"),
        ("const DEFAULT_RING_GLOW = '#ffc300';", "const DEFAULT_RING_GLOW = '#3c6fa5';"),
        ("{estourado:'#ff6b74', critico:'#ff6b74', atencao:'#ffc300', confortavel:'#3fd6c6'}",
         "{estourado:'#c8483b', critico:'#c8483b', atencao:'#c58a1a', confortavel:'#2f8a5c'}"),
        ("<span class=\"v\" style=\"${hhSaldoFinal<0?'color:#ff6b74;':''}\">", "<span class=\"v\" style=\"${hhSaldoFinal<0?'color:#b42318;':''}\">"),
        ("style=\"${saldoFinalRsTotal<0?'color:#ff6b74;':''}font-size:17px;\"", "style=\"${saldoFinalRsTotal<0?'color:#b42318;':''}font-size:17px;\""),
        ("const needleColor = critical ? '#ff6b74' : '#fff';", "const needleColor = critical ? 'var(--pro-crit)' : 'var(--pro-text)';"),
        ("${b2x.toFixed(1)},${b2y.toFixed(1)}\" fill=\"${needleColor}\"/>", "${b2x.toFixed(1)},${b2y.toFixed(1)}\" style=\"fill:${needleColor}\"/>"),
        ("r=\"4.5\" fill=\"${needleColor}\"/>", "r=\"4.5\" style=\"fill:${needleColor}\"/>"),
        ("<span class=\"gv\" style=\"${critical?'color:#ff6b74;':''}\">", "<span class=\"gv\" style=\"${critical?'color:#b42318;':''}\">"),
        ("stroke=\"${major?'rgba(255,255,255,.7)':'rgba(255,255,255,.3)'}\"", "stroke=\"${major?'#7a8391':'#b8bfc8'}\""),
        ("font-size=\"11\" font-weight=\"700\" fill=\"#fff\">${i*10}</text>", "font-size=\"11\" font-weight=\"600\" style=\"fill:var(--pro-text-2)\">${i*10}</text>"),
        ("<circle cx=\"${cx}\" cy=\"${cy}\" r=\"10\" fill=\"var(--navy)\" stroke=\"rgba(255,255,255,.35)\" stroke-width=\"2\"/>",
         "<circle cx=\"${cx}\" cy=\"${cy}\" r=\"9\" style=\"fill:var(--pro-text); stroke:var(--pro-surface-2)\" stroke-width=\"2\"/>"),
        ("fill=\"none\" stroke=\"rgba(255,255,255,.16)\" stroke-width=\"9\"/>", "fill=\"none\" style=\"stroke:var(--pro-line-2)\" stroke-width=\"9\"/>"),
    ],
    "efetivo": [
        ("style=\"stroke:rgba(255,255,255,.14);\" stroke-width=\"${sw}\"/>", "style=\"stroke:var(--pro-line-2);\" stroke-width=\"${sw}\"/>"),
        ("class=\"donut-center-label\" style=\"font-size:22px; fill:#fff;\">", "class=\"donut-center-label\" style=\"font-size:22px; font-weight:600; fill:var(--pro-text);\">"),
        ("style=\"font-size:9.5px; fill:rgba(255,255,255,.62); font-family:var(--font-body);\">presentes</text>", "style=\"font-size:9.5px; fill:var(--pro-text-3); font-family:var(--font-body);\">presentes</text>"),
        ("<div class=\"empty-state\" style=\"padding:6px 0; color:rgba(255,255,255,.65);\">", "<div class=\"empty-state\" style=\"padding:6px 0; color:var(--pro-text-3);\">"),
    ],
}


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def write(p, s):
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(s)


def extract_bundle(template, built):
    i = template.index(PLACEHOLDER)
    pre, post = template[:i], template[i + len(PLACEHOLDER):]
    if not (built.startswith(pre) and built.endswith(post)):
        sys.exit("Página publicada fora de sincronia com o template; rode o build antes.")
    return built[len(pre):len(built) - len(post)]


def theme(name, html, css):
    html, n = FONTS_RE.subn(FONTS, html, count=1)
    assert n == 1, f"{name}: link de fontes não encontrado"

    block = f'<style id="bm-pro">\n{css}</style>\n'
    html, n = re.subn(r'<style id="bm-pro">.*?</style>\n', lambda m: block, html, flags=re.S)
    if n == 0:
        i = html.index("</style>\n") + len("</style>\n")  # fim da folha principal
        html = html[:i] + block + html[i:]

    html, n = BRAND_RE.subn(lambda m: m.group(1) + BRAND + m.group(3), html, count=1)
    assert n == 1, f"{name}: cabeçalho não encontrado"

    html = html.replace('<span class="eyebrow">// ', '<span class="eyebrow">')

    for old, new in JS_COLOR_SWAPS.get(name, []):
        if new in html:
            continue
        assert html.count(old) == 1, f"{name}: literal não encontrado: {old}"
        html = html.replace(old, new)
    return html


def main():
    css = read(os.path.join(ROOT, "src", "theme", "pro.css"))
    for name in PANELS:
        tpath = os.path.join(ROOT, "src", f"{name}.html")
        bpath = os.path.join(ROOT, f"{name}.html")
        template = read(tpath)
        bundle = extract_bundle(template, read(bpath))
        new_template = theme(name, template, css)
        write(tpath, new_template)
        write(bpath, new_template.replace(PLACEHOLDER, bundle, 1))
        print(f"{name}: tema aplicado")


if __name__ == "__main__":
    main()
