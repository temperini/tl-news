#!/usr/bin/env python3
"""Gera o site estático "O Puro Suco do Direito Previdenciário" a partir de data/items.json.

Uso:  python3 build.py
Saída: index.html (10 notícias mais recentes), arquivo/index.html e arquivo/AAAA-MM.html (anteriores, por data).
"""
import json, html, os, sys
from datetime import datetime, date
from zoneinfo import ZoneInfo
from collections import defaultdict

ROOT = os.path.dirname(os.path.abspath(__file__))
TOP_N = 10
TITLE = "O Puro Suco do Direito Previdenciário"
CATS = {
    "legislacao": ("Legislação", "#7cc4ff"),
    "jurisprudencia": ("Jurisprudência", "#e6d6ff"),
    "inss": ("INSS e Previdência", "#00ff10"),
    "fiscal": ("Fiscal e Economia", "#fff200"),
}
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
DIAS = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo"]
ICONS = {
    "legislacao": '<path d="M4 20h16M6 20V9l6-5 6 5v11M10 20v-6h4v6"/>',
    "jurisprudencia": '<path d="M12 3v18M5 7h14M7 7l-3 7a3 3 0 0 0 6 0zM17 7l-3 7a3 3 0 0 0 6 0z"/>',
    "inss": '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 8h8M8 12h8M8 16h5"/>',
    "fiscal": '<path d="M4 19V9m6 10V5m6 14v-7m4 7H2"/>',
}
e = html.escape


def svg(name, cls="ic"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'


def d_ptbr(iso, weekday=False):
    d = date.fromisoformat(iso)
    s = f"{d.day} de {MESES[d.month - 1]} de {d.year}"
    return f"{DIAS[d.weekday()]}, {s}" if weekday else s


def d_curta(iso):
    d = date.fromisoformat(iso)
    return f"{d.day:02d}/{d.month:02d}/{d.year}"


def load():
    items = json.load(open(os.path.join(ROOT, "data", "items.json"), encoding="utf-8"))
    items.sort(key=lambda i: (i["published"], i.get("impact", 0), i.get("collected", "")), reverse=True)
    return items


def card(it, rank=None, feat=False, base=""):
    label, color = CATS[it["category"]]
    img = it.get("image") or ""
    media = ""
    if img:
        media = (f'<img class="photo" src="{e(img)}" alt="" loading="{"eager" if feat else "lazy"}" decoding="async" '
                 f'referrerpolicy="no-referrer" onerror="this.remove()">')
    pips = "".join(f'<u class="{"on" if k < it.get("impact", 1) else ""}"></u>' for k in range(4))
    bullets = "".join(f"<li>{e(b)}</li>" for b in it.get("bullets", []))
    rank_html = f'<span class="rank num">{rank:02d}</span>' if rank else ""
    tpl = f"""<template class="ficha-tpl">
<div class="f-media">{media}<div class="f-fallback" style="--c:{color}"><img src="{base}assets/selo.png" alt=""></div></div>
<div class="f-body">
<div class="meta"><span class="tag" style="--c:{color}">{svg(it["category"])}{e(label)}</span><span class="ap">{e(it["source"])} · {d_curta(it["published"])}</span></div>
<h2>{e(it["title"])}</h2>
<p class="lead">{e(it["summary"])}</p>
<h3>Pontos-chave</h3><ul class="pts">{bullets}</ul>
<h3>Por que importa</h3><p>{e(it.get("why", ""))}</p>
<div class="impact-row"><span>Impacto estimado</span><i class="pips">{pips}</i></div>
</div></template>"""
    return f"""<article class="card{' feat' if feat else ''}" data-id="{e(it["id"])}" data-cat="{it["category"]}" data-date="{it["published"]}" style="--c:{color}" data-text="{e((it["title"] + " " + it["summary"] + " " + it["source"] + " " + label).lower())}">
<button class="open" type="button" aria-label="Abrir: {e(it["title"])}"></button>
<div class="art"><div class="fb"><img src="{base}assets/selo.png" alt=""></div>{media}{rank_html}
<button class="save" type="button" aria-pressed="false" aria-label="Salvar notícia" data-id="{e(it["id"])}"><svg class="ic" viewBox="0 0 24 24"><path d="M6 3h12v18l-6-4-6 4z"/></svg></button></div>
<div class="cbody">
<div class="meta"><span class="tag">{svg(it["category"])}{e(label)}</span><span class="ap">{e(it["source"])} · {d_curta(it["published"])}</span></div>
<h3 class="ct">{e(it["title"])}</h3>
<p class="cs">{e(it["summary"])}</p>
<div class="foot"><span class="impact" title="Impacto estimado"><i class="pips">{pips}</i></span><span class="more">Ver detalhes <svg class="ic" viewBox="0 0 24 24"><path d="m9 6 6 6-6 6"/></svg></span></div>
</div>
{tpl}
<a class="src-link" hidden href="{e(it["url"])}" data-src="1"></a>
</article>"""


def shell(title, body, base, active, extra_head=""):
    nav = [("hoje", "Hoje", base + "index.html", '<path d="M3 11 12 4l9 7M5 10v10h14V10"/>'),
           ("arquivo", "Arquivo", base + "arquivo/index.html", '<path d="M4 7h16M5 7v13h14V7M9 11h6M4 3h16v4H4z"/>'),
           ("salvas", "Salvas", "#", '<path d="M6 3h12v18l-6-4-6 4z"/>'),
           ("fontes", "Fontes", base + "index.html#fontes", '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>')]
    nav_html = "".join(
        f'<a class="nav-i{" on" if k == active else ""}" href="{h}" data-nav="{k}"><svg class="ic" viewBox="0 0 24 24">{ic}</svg><span>{l}</span>{"<b class=badge id=savedCount hidden></b>" if k == "salvas" else ""}</a>'
        for k, l, h, ic in nav)
    return f"""<!doctype html>
<html lang="pt-BR" data-base="{base}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="Briefing diário com as 10 principais notícias e mudanças legais do direito previdenciário, por Tech Lemonade.">
<meta name="theme-color" content="#0b1710">
<link rel="icon" type="image/png" href="{base}assets/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Montserrat:wght@600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{base}assets/style.css">
<script>try{{var t=localStorage.getItem('tl-theme');if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
{extra_head}
</head>
<body>
<header class="hud">
  <a class="brand" href="https://techlemonade.org" target="_blank" rel="noopener noreferrer" aria-label="Tech Lemonade, abrir site em nova aba">
    <img class="logo l-dark" src="{base}assets/logo-escuro.png" alt="Tech Lemonade"><img class="logo l-light" src="{base}assets/logo-claro.png" alt="Tech Lemonade">
  </a>
  <span class="hud-title">{e(TITLE)} 🍋</span>
  <div class="hud-sp"></div>
  <label class="search"><svg class="ic" viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg><input id="q" type="search" placeholder="Buscar" aria-label="Buscar notícias" autocomplete="off"></label>
  <button class="ib" id="theme" type="button" aria-label="Alternar tema claro e escuro"><svg class="ic" viewBox="0 0 24 24"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg></button>
</header>
<nav class="rail" aria-label="Navegação">{nav_html}</nav>
<main id="topo">
{body}
</main>
<footer class="foot-site">
  <div class="wrap-in">
    <div class="sign"><img class="selo" src="{base}assets/selo.png" alt=""><div><b>Feito pela Tech Lemonade</b><span>o puro suco do futuro!</span></div></div>
    <p>Conteúdo informativo e curado automaticamente de fontes oficiais e veículos verificados. Confirme sempre no texto oficial antes de usar em parecer ou petição.</p>
  </div>
</footer>
<div class="scrim" id="scrim" hidden></div>
<aside class="ficha doc" id="ficha" role="dialog" aria-modal="true" aria-label="Detalhes da notícia" hidden tabindex="-1">
  <div class="f-top"><button class="ib" id="fClose" type="button" aria-label="Fechar"><svg class="ic" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6 6 18"/></svg></button></div>
  <div class="f-scroll" id="fBody"></div>
  <div class="f-actions"><a class="bt p" id="fLink" href="#" target="_blank" rel="noopener noreferrer">Ler matéria original <svg class="ic" viewBox="0 0 24 24"><path d="M7 17 17 7M8 7h9v9"/></svg></a><button class="bt" id="fSave" type="button">Salvar</button><button class="bt" id="fCopy" type="button">Copiar resumo</button></div>
</aside>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<script src="{base}assets/app.js"></script>
</body></html>"""


def kpis(items):
    hi = sum(1 for i in items if i.get("impact", 0) >= 4)
    srcs = len({i["source"] for i in items})
    return (f'<div class="kpis"><div class="kpi"><small>Notícias hoje</small><b class="num" data-n="{len(items)}">{len(items)}</b></div>'
            f'<div class="kpi"><small>Alto impacto</small><b class="num" data-n="{hi}">{hi}</b></div>'
            f'<div class="kpi"><small>Fontes</small><b class="num" data-n="{srcs}">{srcs}</b></div></div>')


def sources_block(items):
    names = sorted({i["source"] for i in items})
    base = ["Diário Oficial da União", "Planalto", "gov.br/previdencia", "gov.br/inss", "Câmara dos Deputados", "Senado Federal", "STF", "STJ", "TNU", "IBDP", "Migalhas", "Conjur", "JOTA", "Agência Brasil"]
    allp = list(dict.fromkeys(base + names))
    return ('<section class="sources" id="fontes"><h2>Fontes monitoradas</h2><div class="pills">'
            + "".join(f"<span>{e(n)}</span>" for n in allp) + "</div></section>")


def build_index(items, meta):
    top = items[:TOP_N]
    cards = "".join(card(it, rank=i + 1, feat=(i == 0)) for i, it in enumerate(top))
    chips = '<button class="chip" type="button" aria-pressed="true" data-f="all"><i></i>Todas</button>' + "".join(
        f'<button class="chip" type="button" aria-pressed="false" data-f="{k}" style="--c:{c}"><i></i>{l}</button>' for k, (l, c) in CATS.items())
    chips += '<button class="chip" type="button" aria-pressed="false" data-f="saved" style="--c:#fff200"><i></i>Salvas</button>'
    upd = meta["updated_label"]
    body = f"""<section class="hero">
  <div class="hero-in">
    <p class="eyebrow">Edição de {e(d_ptbr(meta["edition"], True))}</p>
    <h1>O Puro <span class="hl">Suco</span> do Direito Previdenciário <span class="lemon" aria-hidden="true">🍋</span></h1>
    <p class="sub">por <strong>Tech Lemonade</strong>. As {len(top)} notícias e mudanças legais mais recentes, reunidas de fontes oficiais e veículos verificados. {e(upd)}</p>
  </div>
  {kpis(top)}
</section>
<div class="filters" id="filters" role="group" aria-label="Filtrar por categoria">{chips}</div>
<section class="grid" id="grid" aria-live="polite">{cards}</section>
<p class="empty" id="empty" hidden>Nenhuma notícia encontrada. Tente outra busca ou filtro.</p>
<section class="older"><a class="bt p" href="arquivo/index.html">Ver notícias anteriores <svg class="ic" viewBox="0 0 24 24"><path d="m9 6 6 6-6 6"/></svg></a></section>
{sources_block(items)}"""
    return shell(TITLE + " | Tech Lemonade", body, "", "hoje", '<meta property="og:title" content="O Puro Suco do Direito Previdenciário 🍋 por Tech Lemonade">')


def group_months(rest):
    months = defaultdict(list)
    for it in rest:
        months[it["published"][:7]].append(it)
    return dict(sorted(months.items(), reverse=True))


def build_archive(items):
    rest = items[TOP_N:]
    months = group_months(rest)
    arq = os.path.join(ROOT, "arquivo")
    os.makedirs(arq, exist_ok=True)
    for f in os.listdir(arq):
        if f.endswith(".html"):
            os.remove(os.path.join(arq, f))
    nav_months = "".join(
        f'<a class="mcard" href="{m}.html"><b class="num">{MESES[int(m[5:]) - 1].capitalize()}</b><span>{m[:4]}</span><em>{len(v)} notícia{"s" if len(v) != 1 else ""}</em></a>'
        for m, v in months.items())
    if not rest:
        nav_months = '<p class="empty" style="display:block">O arquivo começa quando houver mais de 10 notícias.</p>'
    body = f"""<section class="hero small"><div class="hero-in"><p class="eyebrow">Arquivo</p>
<h1>Notícias <span class="hl">anteriores</span></h1>
<p class="sub">Tudo o que saiu da página principal, organizado por mês e por data de publicação.</p></div></section>
<section class="months">{nav_months}</section>"""
    pages = {"index.html": shell("Arquivo | " + TITLE, body, "../", "arquivo")}
    for m, v in months.items():
        days = defaultdict(list)
        for it in v:
            days[it["published"]].append(it)
        days = dict(sorted(days.items(), reverse=True))
        dchips = "".join(f'<a class="chip" href="#d{d}"><i></i>{d_curta(d)[:5]}</a>' for d in days)
        sections = "".join(
            f'<section class="day" id="d{d}"><h2><span class="num">{d_ptbr(d)}</span><em>{DIAS[date.fromisoformat(d).weekday()]}</em></h2><div class="grid">'
            + "".join(card(it, base="../") for it in lst) + "</div></section>" for d, lst in days.items())
        body = f"""<section class="hero small"><div class="hero-in"><p class="eyebrow"><a href="index.html">Arquivo</a> / {m[:4]}</p>
<h1>{MESES[int(m[5:]) - 1].capitalize()} <span class="hl">{m[:4]}</span></h1>
<p class="sub">{len(v)} notícia{"s" if len(v) != 1 else ""} em {len(days)} data{"s" if len(days) != 1 else ""}.</p></div></section>
<div class="filters">{dchips}</div>
<div id="grid" class="days">{sections}</div>
<p class="empty" id="empty" hidden>Nenhuma notícia encontrada.</p>"""
        pages[f"{m}.html"] = shell(f"{MESES[int(m[5:]) - 1].capitalize()} {m[:4]} | Arquivo | " + TITLE, body, "../", "arquivo")
    for name, content in pages.items():
        open(os.path.join(arq, name), "w", encoding="utf-8").write(content)
    return len(pages)


def main():
    items = load()
    now = datetime.now(ZoneInfo("America/Sao_Paulo"))
    meta_path = os.path.join(ROOT, "data", "meta.json")
    meta = {}
    if os.path.exists(meta_path):
        meta = json.load(open(meta_path, encoding="utf-8"))
    edition = now.date().isoformat()
    meta = {"edition": edition, "updated_label": f"Atualizado em {now.day:02d}/{now.month:02d}/{now.year} às {now:%H:%M} (Brasília)."}
    json.dump(meta, open(meta_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(build_index(items, meta))
    n = build_archive(items)
    print(f"ok: {len(items)} notícias, {min(len(items), TOP_N)} na principal, {n} páginas de arquivo")


if __name__ == "__main__":
    main()
