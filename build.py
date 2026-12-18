"""Génère le site statique : pages, articles, liste des actualités et css/site.css.

- src/pages/*.html : contenu de chaque page. 1re ligne : <!--PAGE section=… page=… out=…-->
- src/partials/header.html et footer.html : en-tête et pied de page communs
- src/templates/article.html : gabarit d'un article
- content/articles/*.md : articles (en-tête YAML + texte Markdown), écrits avec l'éditeur /admin (Sveltia CMS)
- css/site.css = tokens + composants, sans commentaires (1 seule requête CSS)
- le sprite d'icônes est intégré à chaque page, limité aux icônes qu'elle utilise

Dépendance : PyYAML (pip install pyyaml), pour lire l'en-tête des articles.
"""
from pathlib import Path
from datetime import date
import html
import re
import shutil
import struct
import sys

try:
    import yaml
except ImportError:
    sys.exit("PyYAML manque : lancer « pip install pyyaml » puis relancer python3 build.py")

root = Path(__file__).parent
CATEGORIES = ["Évènement", "Étude", "Outil", "Prise de parole"]
PER_PAGE = 20          # articles par page de la liste des actualités
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
        "septembre", "octobre", "novembre", "décembre"]

# ---------------------------------------------------------------- CSS
css = (root/"css/tokens.css").read_text(encoding="utf-8") + "\n" + (root/"css/components.css").read_text(encoding="utf-8")
css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
css = re.sub(r"\n\s*\n+", "\n", css)
(root/"css/site.css").write_text(css, encoding="utf-8")

header = (root/"src/partials/header.html").read_text(encoding="utf-8")
footer = (root/"src/partials/footer.html").read_text(encoding="utf-8")
sprite_all = (root/"assets/icons/sprite.svg").read_text(encoding="utf-8")
symbols = {re.search(r'id="([^"]+)"', s).group(1): s for s in re.findall(r"<symbol.*?</symbol>", sprite_all, flags=re.S)}
HREF = {  # pages du site (clé utilisée dans les gabarits → fichier généré)
    "accueil": "index.html", "qui": "qui-sommes-nous.html", "gt": "les-groupes-de-travail.html",
    "manifeste": "manifeste-de-lassociation.html", "membres": "nos-membres.html",
    "outils": "nos-outils-et-referentiels.html", "etudes": "nos-etudes-et-essais.html",
    "ressources": "ressources-complementaires.html", "faq": "foire-aux-questions.html",
    "actus": "actualites.html", "contact": "contact.html",
}
SECTIONS = ["asso", "ressources", "actus", "contact"]
errors = []


def fr_date(d):
    return f"{d.day}{'er' if d.day == 1 else ''} {MOIS[d.month - 1]} {d.year}"


def image_size(path):
    """Largeur et hauteur d'une image WebP, PNG ou JPEG, sans dépendance."""
    data = path.read_bytes()
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        kind = data[12:16]
        if kind == b"VP8 ":
            w, h = struct.unpack("<HH", data[26:30]); return w & 0x3FFF, h & 0x3FFF
        if kind == b"VP8L":
            b = int.from_bytes(data[21:25], "little"); return (b & 0x3FFF) + 1, ((b >> 14) & 0x3FFF) + 1
        if kind == b"VP8X":
            return int.from_bytes(data[24:27], "little") + 1, int.from_bytes(data[27:30], "little") + 1
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", data[16:24])
    if data[:2] == b"\xff\xd8":
        i = 2
        while i < len(data):
            marker, size = data[i + 1], struct.unpack(">H", data[i + 2:i + 4])[0]
            if marker in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", data[i + 5:i + 9]); return w, h
            i += 2 + size
    return None


# ---------------------------------------------------------------- Markdown
# Sous-ensemble produit par l'éditeur (boutons limités dans admin/config.yml) :
# ## et ### titres, paragraphes, listes à puces et numérotées, citations,
# gras, italique, liens, images ![texte alternatif](adresse "légende").
def inline(t, prefix):
    keep = {}
    def stash(s):
        keep[f"\x00{len(keep)}\x00"] = s; return f"\x00{len(keep) - 1}\x00"
    t = re.sub(r"\\([\\`*_{}\[\]()#+\-.!>~|])", lambda m: stash(html.escape(m.group(1))), t)
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", lambda m: stash(f"<code>{m.group(1)}</code>"), t)
    def link(m):
        url = local_url(html.unescape(m.group(2)).strip(), prefix)
        return stash(f'<a href="{html.escape(url)}">') + m.group(1) + stash("</a>")
    t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", link, t)
    t = re.sub(r"\*\*(.+?)\*\*|__(.+?)__", lambda m: f"<strong>{m.group(1) or m.group(2)}</strong>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?!\w)|(?<!\w)_(?!\s)(.+?)(?<!\s)_(?!\w)", lambda m: f"<em>{m.group(1) or m.group(2)}</em>", t)
    t = re.sub(r"(\\|  )\n", "<br>\n", t)
    for k, v in keep.items():
        t = t.replace(k, v)
    return t


def local_url(url, prefix):
    """Adresses du dépôt (/assets/…) et anciennes adresses greenit.eco → liens du nouveau site."""
    if url.startswith("/") and not url.startswith("//"):
        return prefix + url.lstrip("/")
    m = re.match(r"https?://(?:www\.)?greenit\.eco/([^?#]*?)/?(#.*)?$", url)
    if m:
        path, anchor = m.group(1), m.group(2) or ""
        if path in OLD_PAGES:
            return prefix + OLD_PAGES[path] + anchor
        if path in ARTICLE_BY_SLUG:
            return prefix + "actualites/" + ARTICLE_BY_SLUG[path] + ".html" + anchor
    return url


def figure(alt, src, title, prefix, where, lazy=True):
    if not alt.strip():
        errors.append(f"{where} : image sans texte alternatif ({src})")
    src_local = local_url(src, prefix)
    size = image_size(root/src.lstrip("/")) if src.startswith("/") and (root/src.lstrip("/")).exists() else None
    if src.startswith("/") and size is None:
        errors.append(f"{where} : image introuvable ({src})")
    dims = f' width="{size[0]}" height="{size[1]}"' if size else ""
    load = ' loading="lazy" decoding="async"' if lazy else ' decoding="async"'
    cap = f"<figcaption>{inline(title, prefix)}</figcaption>" if title else ""
    return f'<figure><img src="{html.escape(src_local)}" alt="{html.escape(alt.strip())}"{dims}{load}>{cap}</figure>'


CALLOUTS = {"vert": "Encadré", "gris": "Encadré", "noir": "Encadré"}


def markdown(md, prefix, where, levels=None):
    md = md.strip().replace("\r\n", "\n")
    boxes = []
    def box(m):   # :::encadre vert … ::: → encadré aux couleurs de la charte
        color = m.group(1) if m.group(1) in CALLOUTS else "vert"
        boxes.append((color, m.group(2)))
        return f"\n\n\x01BOX{len(boxes) - 1}\x01\n\n"
    md = re.sub(r"^:::\s*encadre\s*(\w*)\s*\n(.*?)\n:::\s*$", box, md, flags=re.S | re.M)
    out, blocks = [], re.split(r"\n\s*\n", md)
    if levels is None:   # niveaux de titres utilisés → h2, h3, h4 sans saut (le h1 est le titre)
        used = sorted({len(m.group(1)) for b in blocks for m in [re.match(r"\s*(#{1,6})\s", b)] if m})
        levels = {lv: min(2 + i, 4) for i, lv in enumerate(used)}
    for b in blocks:
        b = b.rstrip()
        if not b.strip():
            continue
        m = re.fullmatch(r"\x01BOX(\d+)\x01", b.strip())
        if m:
            color, inner = boxes[int(m.group(1))]
            out.append(f'<div class="callout callout--{color}">{markdown(inner, prefix, where, levels)}</div>'); continue
        m = re.fullmatch(r"(#{1,6})\s+(.+)", b.strip())
        if m:
            level = levels.get(len(m.group(1)), 4)
            out.append(f"<h{level}>{inline(m.group(2).strip(), prefix)}</h{level}>"); continue
        m = re.fullmatch(r'!\[([^\]]*)\]\(([^)\s]+)(?:\s+"([^"]*)")?\)', b.strip())
        if m:
            out.append(figure(m.group(1), m.group(2), m.group(3), prefix, where)); continue
        if all(l.startswith(">") for l in b.split("\n")):
            inner = "\n".join(re.sub(r"^>\s?", "", l) for l in b.split("\n"))
            out.append(f"<blockquote>{markdown(inner, prefix, where, levels)}</blockquote>"); continue
        lines = b.split("\n")
        if re.match(r"\s*([-*+]|\d+[.)])\s+", lines[0]):
            ordered = bool(re.match(r"\s*\d+[.)]\s+", lines[0]))
            items = []
            for l in lines:
                if re.match(r"\s*([-*+]|\d+[.)])\s+", l):
                    items.append(re.sub(r"^\s*([-*+]|\d+[.)])\s+", "", l))
                else:
                    items[-1] += "\n" + l.strip()
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{inline(i, prefix)}</li>" for i in items) + f"</{tag}>"); continue
        out.append(f"<p>{inline(b.strip(), prefix)}</p>")
    return "\n".join(out)


# ---------------------------------------------------------------- articles
OLD_PAGES = {"": HREF["accueil"], "qui-sommes-nous": HREF["qui"], "les-groupes-de-travail": HREF["gt"],
             "manifeste-de-lassociation": HREF["manifeste"], "nos-membres": HREF["membres"],
             "nos-outils-et-referentiels": HREF["outils"], "nos-etudes-et-essais": HREF["etudes"],
             "ressources-complementaires": HREF["ressources"], "foire-aux-questions": HREF["faq"],
             "actualites": HREF["actus"], "contact": HREF["contact"]}
articles, ARTICLE_BY_SLUG = [], {}
for f in sorted((root/"content/articles").glob("*.md")):
    raw = f.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n?(.*)", raw, re.S)
    if not m:
        errors.append(f"{f.name} : en-tête YAML absent"); continue
    meta, body = yaml.safe_load(m.group(1)) or {}, m.group(2)
    if meta.get("draft"):
        continue
    slug = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", f.stem)
    d = meta.get("date")
    d = d if isinstance(d, date) else date.fromisoformat(str(d)[:10]) if d else None
    for field, label in [("title", "titre"), ("summary", "résumé"), ("category", "catégorie")]:
        if not str(meta.get(field) or "").strip():
            errors.append(f"{f.name} : {label} manquant")
    if not d:
        errors.append(f"{f.name} : date manquante")
    if meta.get("category") and meta["category"] not in CATEGORIES:
        errors.append(f"{f.name} : catégorie inconnue « {meta['category']} »")
    if meta.get("image") and not str(meta.get("image_alt") or "").strip():
        errors.append(f"{f.name} : l'image principale n'a pas de texte alternatif")
    articles.append({**meta, "file": f.name, "slug": slug, "date": d or date.today(), "body": body})
    ARTICLE_BY_SLUG[slug] = slug
articles.sort(key=lambda a: (a["date"], a["file"]), reverse=True)


def news_item(a, prefix, h="h3", summary=True):
    p = f'\n            <p>{html.escape(str(a["summary"]).strip())}</p>' if summary else ""
    return f'''          <li class="news">
            <p class="news__meta"><time datetime="{a["date"].isoformat()}">{fr_date(a["date"])}</time><span class="tag">{html.escape(a["category"])}</span></p>
            <{h}><a href="{prefix}actualites/{a["slug"]}.html">{html.escape(a["title"])}</a></{h}>{p}
          </li>'''


def newslist(items, prefix, summary=True):
    return '<ul class="newslist" role="list">\n' + "\n".join(news_item(a, prefix, summary=summary) for a in items) + "\n        </ul>"


def finish(text, meta, prefix, src_name):
    """En-tête, pied de page, liens, sprite."""
    text = text.replace("<!--HEADER-->", header).replace("<!--FOOTER-->", footer)
    for sec in SECTIONS:
        cur = meta["section"] == sec
        text = text.replace("{{cur:%s}}" % sec, " is-current" if cur else "")
        text = text.replace("{{sr:%s}}" % sec, '<span class="sr"> (rubrique actuelle)</span>' if cur else "")
    for key, href in HREF.items():
        text = text.replace("{{href:%s}}" % key, prefix + href)
        text = text.replace("{{page:%s}}" % key, ' aria-current="page"' if meta["page"] == key else "")
    text = text.replace("{{root}}", prefix)
    used = set(re.findall(r'href="#((?:i|logo)-[a-z_-]+)"', text))
    sprite = '<svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true" style="display:none">' + "".join(symbols[u] for u in sorted(used) if u in symbols) + "</svg>"
    text = text.replace("<!--SPRITE-->", sprite)
    assert "{{" not in text, f"repère restant dans {src_name} : {re.search(r'{{[^}]*}}', text).group(0)}"
    return text, len(used)


# ---------------------------------------------------------------- pages
for src in sorted((root/"src/pages").glob("*.html")):
    text = src.read_text(encoding="utf-8")
    meta = dict(re.findall(r"(\w+)=(\S+?)(?=\s|-->)", text.split("\n", 1)[0]))
    text = text.split("\n", 1)[1]
    m = re.search(r"<!--NEWSLIST:(\d+)-->", text)
    if m:   # dernières actualités (accueil)
        text = text.replace(m.group(0), newslist(articles[:int(m.group(1))], "", summary=False))
    if "<!--NEWSLIST:all-->" in text:   # liste paginée (actualités)
        pages = [articles[i:i + PER_PAGE] for i in range(0, max(len(articles), 1), PER_PAGE)]
        for n, chunk in enumerate(pages, 1):
            out = meta["out"] if n == 1 else meta["out"].replace(".html", f"-{n}.html")
            nav = []
            if n > 1:
                nav.append(f'<a class="btn btn--outline" href="{meta["out"] if n == 2 else meta["out"].replace(".html", f"-{n - 1}.html")}">Articles plus récents</a>')
            if n < len(pages):
                nav.append(f'<a class="btn btn--outline" href="{meta["out"].replace(".html", f"-{n + 1}.html")}">Articles plus anciens</a>')
            page_text = (text.replace("<!--NEWSLIST:all-->", newslist(chunk, ""))
                             .replace("<!--NEWSCOUNT-->", f"{len(articles)} articles" + (f", page {n} sur {len(pages)}" if len(pages) > 1 else ""))
                             .replace("<!--NEWSNAV-->", f'<p class="pager">{"".join(nav)}</p>' if nav else ""))
            page_text, _ = finish(page_text, meta, "", src.name)
            (root/out).write_text(page_text, encoding="utf-8")
        for old in root.glob(meta["out"].replace(".html", "-*.html")):
            if int(re.search(r"-(\d+)\.html$", old.name).group(1)) > len(pages):
                old.unlink()
        print(f"{meta['out']} : {len(pages)} page(s), {len(articles)} articles")
        continue
    text, n_icons = finish(text, meta, "", src.name)
    (root/meta["out"]).write_text(text, encoding="utf-8")
    print(f"{meta['out']} : {n_icons} icônes")

# ---------------------------------------------------------------- pages article
tpl = (root/"src/templates/article.html").read_text(encoding="utf-8")
outdir = root/"actualites"
if outdir.exists():
    shutil.rmtree(outdir)
outdir.mkdir()
P = "../"
for i, a in enumerate(articles):
    where = a["file"]
    hero = ""
    if a.get("image"):
        hero = figure(str(a.get("image_alt") or ""), a["image"], None, P, where, lazy=False).replace("<figure>", '<figure class="article__img">', 1)
    sources = [s for s in (a.get("sources") or []) if s and s.get("url")]
    src_html = ""
    if sources:
        lis = "".join(f'<li><a href="{html.escape(local_url(str(s["url"]).strip(), P))}">{html.escape(str(s.get("title") or s["url"]).strip())}</a></li>' for s in sources)
        src_html = f'<section class="article__sources" aria-labelledby="t-sources"><h2 id="t-sources">Sources</h2><ul>{lis}</ul></section>'
    others = [o for o in articles if o is not a][:3]
    text = (tpl.replace("{{title}}", html.escape(a["title"]))
               .replace("{{description}}", html.escape(str(a["summary"]).strip()))
               .replace("{{date_iso}}", a["date"].isoformat())
               .replace("{{date}}", fr_date(a["date"]))
               .replace("{{category}}", html.escape(a["category"]))
               .replace("{{summary}}", html.escape(str(a["summary"]).strip()))
               .replace("{{image}}", hero)
               .replace("{{body}}", markdown(a["body"], P, where))
               .replace("{{sources}}", src_html)
               .replace("{{related}}", newslist(others, P, summary=False)))
    text, _ = finish(text, {"section": "actus", "page": "article"}, P, where)
    (outdir/f"{a['slug']}.html").write_text(text, encoding="utf-8")
    stem = a["file"][:-3]
    if stem != a["slug"]:   # adresse avec la date (lien « voir sur le site » de l'éditeur) → redirection
        t = html.escape(a["title"])
        (outdir/f"{stem}.html").write_text(
            f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="robots" content="noindex">'
            f'<link rel="canonical" href="{a["slug"]}.html"><meta http-equiv="refresh" content="0; url={a["slug"]}.html">'
            f'<title>{t}</title></head><body><p><a href="{a["slug"]}.html">{t}</a></p></body></html>', encoding="utf-8")
    if len(a["title"]) > 70:
        print(f"  avertissement : titre de plus de 70 caractères ({where})")
print(f"actualites/ : {len(articles)} articles")
print(f"site.css {len(css)} o")

if errors:
    print("\nERREURS — le site n'est pas publié tant qu'elles ne sont pas corrigées :", *errors, sep="\n- ")
    sys.exit(1)
