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
FONTS = ('<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;650;700'
         '&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">')

BRAND = (
    '<a class="pro-brand" href="index.html" title="BarchMind — início">'
    '<svg class="pro-brand-mark" viewBox="0 0 32 32" aria-hidden="true">'
    '<defs><linearGradient id="pbm-g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2563eb"/><stop offset="1" stop-color="#0891b2"/></linearGradient></defs>'
    '<rect width="32" height="32" rx="7" fill="url(#pbm-g)"/>'
    '<rect x="7" y="16" width="4.5" height="9" rx="1.2" fill="#ffffff"/>'
    '<rect x="13.75" y="11" width="4.5" height="14" rx="1.2" fill="#ffffff"/>'
    '<rect x="20.5" y="6" width="4.5" height="19" rx="1.2" fill="#fdba74"/>'
    '</svg>'
    '<span class="pro-brand-text"><b>BarchMind</b><small>Engenharia e Construção</small></span>'
    '</a>'
)
BRAND_RE = re.compile(r'(<div class="masthead-brand">)(.*?)(\s*<div class="masthead-title">)', re.S)

# Literais de cor no JS (Saúde das OS's): mesmas cores, outra paleta.
JS_COLOR_SWAPS = {
    "saude-os": [
        ("{match:'ALFA', glow:'#ff6b1a', cls:'bm-c-alfa'}", "{match:'ALFA', glow:'#ea580c', cls:'bm-c-alfa'}"),
        ("{match:'BETA', glow:'#3a86ff', cls:'bm-c-beta'}", "{match:'BETA', glow:'#2563eb', cls:'bm-c-beta'}"),
        ("{match:'GAMA', glow:'#2ec4b6', cls:'bm-c-gama'}", "{match:'GAMA', glow:'#0d9488', cls:'bm-c-gama'}"),
        ("{from:0, to:.2, color:'#3a86ff'}", "{from:0, to:.2, color:'#dbeafe'}"),
        ("{from:.2, to:.4, color:'#2ec4b6'}", "{from:.2, to:.4, color:'#bfdbfe'}"),
        ("{from:.4, to:.6, color:'#ffc300'}", "{from:.4, to:.6, color:'#93c5fd'}"),
        ("{from:.6, to:.8, color:'#ff6b1a'}", "{from:.6, to:.8, color:'#f59e0b'}"),
        ("{from:.8, to:1, color:'#e63946'}", "{from:.8, to:1, color:'#ef4444'}"),
        ("const DEFAULT_RING_GLOW = '#ffc300';", "const DEFAULT_RING_GLOW = '#2563eb';"),
        ("{estourado:'#ff6b74', critico:'#ff6b74', atencao:'#ffc300', confortavel:'#3fd6c6'}",
         "{estourado:'#dc2626', critico:'#dc2626', atencao:'#d97706', confortavel:'#16a34a'}"),
        ("<span class=\"v\" style=\"${hhSaldoFinal<0?'color:#ff6b74;':''}\">", "<span class=\"v\" style=\"${hhSaldoFinal<0?'color:var(--pro-crit);':''}\">"),
        ("style=\"${saldoFinalRsTotal<0?'color:#ff6b74;':''}font-size:17px;\"", "style=\"${saldoFinalRsTotal<0?'color:var(--pro-crit);':''}font-size:17px;\""),
        ("const needleColor = critical ? '#ff6b74' : '#fff';", "const needleColor = critical ? 'var(--pro-crit)' : 'var(--pro-text)';"),
        ("${b2x.toFixed(1)},${b2y.toFixed(1)}\" fill=\"${needleColor}\"/>", "${b2x.toFixed(1)},${b2y.toFixed(1)}\" style=\"fill:${needleColor}\"/>"),
        ("r=\"4.5\" fill=\"${needleColor}\"/>", "r=\"4.5\" style=\"fill:${needleColor}\"/>"),
        ("<span class=\"gv\" style=\"${critical?'color:#ff6b74;':''}\">", "<span class=\"gv\" style=\"${critical?'color:var(--pro-crit);':''}\">"),
        ("stroke=\"${major?'rgba(255,255,255,.7)':'rgba(255,255,255,.3)'}\"", "style=\"stroke:${major?'var(--pro-text-3)':'var(--pro-line)'}\""),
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

# Percentuais no padrão brasileiro (vírgula decimal), só exibição.
PCT_SWAPS = [
    ("const fmtPct = n => (n*100).toFixed(0) + '%';",
     "const fmtPct = n => (n*100).toLocaleString('pt-BR', {maximumFractionDigits:0}) + '%';"),
    ("const fmtPct1 = n => (n*100).toFixed(1) + '%';",
     "const fmtPct1 = n => (n*100).toLocaleString('pt-BR', {minimumFractionDigits:1, maximumFractionDigits:1}) + '%';"),
]
JS_COLOR_SWAPS.setdefault("efetivo", []).extend(PCT_SWAPS)
JS_COLOR_SWAPS.setdefault("improdutividades", []).extend(PCT_SWAPS)

# Textos e rodapé padronizados (só apresentação).
FOOTER = ('<footer class="bm-footer"><span class="bm-footer-brand"><b>BarchMind</b> &middot; Engenharia e Construção</span>'
          '<span>Projeto demonstrativo &middot; dados fictícios</span></footer>')
FOOTER_RE = re.compile(r'<footer class="bm-footer">.*?</footer>', re.S)
CREDITS_RE = re.compile(r'<div class="bm-credits">.*?</div>')
TEXT_ALL = {
    "efetivo": [("OS's", "OS"), ("&#128200; Empilhado x Real", "Empilhado × Real"),
                ('<span class="eyebrow">BarchMind &middot; Confronto de Mão de Obra</span>',
                 '<span class="eyebrow">Painel de Confronto &middot; Apontamento &times; Empilhamento</span>')],
    "improdutividades": [("OS's", "OS"), ("<h1>Painel de Improdutividades</h1>", "<h1>Improdutividades</h1>")],
    "saude-os": [("OS's", "OS"), ("FAD's", "FADs")],
}


def standardize(name, html):
    for old, new in TEXT_ALL.get(name, []):
        html = html.replace(old, new)
    if name == "efetivo":
        html = CREDITS_RE.sub(FOOTER, html, count=1)
    else:
        html, n = FOOTER_RE.subn(FOOTER, html, count=1)
        assert n == 1, f"{name}: rodapé não encontrado"
    return html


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
    return standardize(name, html)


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
