"""Génère le site statique : pages, articles, liste des actualités et css/site.css.

- src/pages/*.html : contenu de chaque page. 1re ligne : <!--PAGE section=… page=… out=…-->
- src/partials/header.html et footer.html : en-tête et pied de page communs
- src/templates/article.html : gabarit d'un article
- content/articles/*.md : articles publiés ; content/brouillons/*.md : brouillons et articles programmés
  (en-tête YAML + texte Markdown), écrits avec l'éditeur Pages CMS (.pages.yml)
- css/site.css = tokens + composants, sans commentaires (1 seule requête CSS)
- le sprite d'icônes est intégré à chaque page, limité aux icônes qu'elle utilise

Dépendances : PyYAML (en-tête des articles) et Pillow (images converties en WebP) :
pip install pyyaml pillow. Auteur et date de dernière modification : historique Git.
"""
from pathlib import Path
from datetime import date, datetime
from zoneinfo import ZoneInfo
import html
import re
import shutil
import struct
import subprocess
import sys

try:
    import yaml
except ImportError:
    sys.exit("PyYAML manque : lancer « pip install pyyaml pillow » puis relancer python3 build.py")
try:
    from PIL import Image   # optimisation des images envoyées depuis l'éditeur (facultatif en local)
except ImportError:
    Image = None

root = Path(__file__).parent
CATEGORIES = ["Évènement", "Étude", "Outil", "Prise de parole"]
NO_CAT = "Sans catégorie"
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
    "actus": "actualites.html", "contact": "contact.html", "rejoindre": "nous-rejoindre.html", "ecosysteme": "ecosysteme-green-it.html",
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


ART_IMG = "assets/img/articles"
OPT_DIR = root/ART_IMG/"web"      # copies optimisées (générées, non versionnées)
MAX_W = 1000


def optimise(src, max_w=None):
    """/assets/img/<dossier>/photo.jpg → /assets/img/<dossier>/web/photo.webp (max_w px, qualité 65)."""
    if not src.startswith("/assets/img/") or "/web/" in src:
        return src
    max_w = max_w or MAX_W
    path = root/src.lstrip("/")
    if Image is None or not path.exists():
        return src
    size = image_size(path)
    if path.suffix.lower() == ".webp" and size and size[0] <= max_w and path.stat().st_size < 150_000:
        return src
    opt_dir = path.parent/"web"
    out = opt_dir/(path.stem + ".webp")
    if not out.exists() or out.stat().st_mtime < path.stat().st_mtime:
        opt_dir.mkdir(exist_ok=True)
        im = Image.open(path)
        im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
        if im.width > max_w:
            im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
        im.save(out, "WEBP", quality=65, method=6)
    return "/" + str(out.relative_to(root)).replace("\\", "/")


BOTS = {"", "asso greenit", "github-actions[bot]", "pages cms", "pages-cms[bot]"}
AUTHORS_FILE = root/"content/auteurs.yml"
AUTHORS = {str(k).lower(): str(v) for k, v in (yaml.safe_load(AUTHORS_FILE.read_text(encoding="utf-8")) or {}).items()} if AUTHORS_FILE.exists() else {}


def display_name(name, email=""):
    name = (name or "").strip()
    for key in (name.lower(), (email or "").lower()):
        if key and key in AUTHORS:
            return AUTHORS[key]
    if "@" in name:
        name = re.sub(r"[._-]+", " ", name.split("@")[0]).title()
    if name.lower() in BOTS or name.lower().endswith("[bot]"):
        return "Association Green IT"
    return name


def git_history(path):
    """Auteur de l'article (premier enregistrement) et date de la dernière modification."""
    try:
        out = subprocess.run(["git", "log", "--follow", "--format=%an%x1f%ae%x1f%aI%x1f%s", "--", str(path.relative_to(root))],
                             cwd=root, capture_output=True, text=True, check=True).stdout.strip().split("\n")
    except (OSError, subprocess.CalledProcessError):
        return None, None
    commits = [c.split("\x1f") for c in out if c.count("\x1f") == 3]
    if not commits:
        return None, None
    author = display_name(commits[-1][0], commits[-1][1])
    edits = [c for c in commits[:-1] if "[technique]" not in c[3]]
    updated = date.fromisoformat(edits[0][2][:10]) if edits else None
    return author, updated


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
    t = re.sub(r"~~(.+?)~~", r"<del>\1</del>", t)
    t = re.sub(r"&lt;br\s*/?&gt;", "<br>", t)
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
    src = optimise(src)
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
        if len(lines) >= 2 and all(l.strip().startswith("|") for l in lines) and re.fullmatch(r"\|?[\s:|-]+\|?", lines[1].strip()):
            cells = lambda l: [c.strip() for c in l.strip().strip("|").split("|")]
            head = "".join(f'<th scope="col">{inline(c, prefix)}</th>' for c in cells(lines[0]))
            rows = "".join("<tr>" + "".join(f"<td>{inline(c, prefix)}</td>" for c in cells(l)) + "</tr>" for l in lines[2:])
            out.append(f'<div class="table-wrap" tabindex="0" role="region" aria-label="Tableau"><table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>'); continue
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


def first_published(path):
    """Date à laquelle le fichier est arrivé sur main (fusion de la publication dans l'éditeur)."""
    try:
        out = subprocess.run(["git", "log", "--first-parent", "--diff-filter=A", "--format=%aI", "--", str(path.relative_to(root))],
                             cwd=root, capture_output=True, text=True, check=True).stdout.strip().split("\n")
        return date.fromisoformat(out[-1][:10]) if out and out[-1] else None
    except (OSError, subprocess.CalledProcessError, ValueError):
        return None


def blocks_html(blocks, prefix, where, before=""):
    """Blocs de mise en page de l'éditeur (Decap CMS) → HTML aux couleurs de la charte."""
    out = []
    for b in blocks or []:
        if not isinstance(b, dict):
            continue
        t = b.get("type")
        lvl = 3 if "<h2" in before + "".join(out) else 2   # pas de niveau de titre sauté
        md = lambda key: markdown(str(b.get(key) or ""), prefix, where)
        if t == "texte":
            out.append(f'<div class="bloc bloc--texte prose">{md("texte")}</div>')
        elif t == "image_texte" and b.get("image"):
            side = "droite" if b.get("position") == "droite" else "gauche"
            out.append(f'<div class="bloc bloc--imgtxt bloc--img-{side}">{figure(str(b.get("alt") or ""), str(b["image"]), None, prefix, where)}'
                       f'<div class="prose">{md("texte")}</div></div>')
        elif t == "image" and b.get("image"):
            out.append(f'<div class="bloc bloc--image">{figure(str(b.get("alt") or ""), str(b["image"]), b.get("legende"), prefix, where)}</div>')
        elif t == "encadre":
            color = b.get("couleur") if b.get("couleur") in CALLOUTS else "vert"
            out.append(f'<div class="bloc callout callout--{color} prose">{md("texte")}</div>')
        elif t == "chiffres":
            items = [i for i in (b.get("items") or []) if i and i.get("valeur")]
            if items:
                lis = "".join(f'<li><strong class="kpi__val">{html.escape(str(i["valeur"]))}</strong>'
                              f'<span class="kpi__lbl">{html.escape(str(i.get("libelle") or ""))}</span></li>' for i in items)
                out.append(f'<ul class="bloc kpis" role="list">{lis}</ul>')
        elif t == "citation" and b.get("citation"):
            who = f'<figcaption>{html.escape(str(b["auteur"]))}</figcaption>' if b.get("auteur") else ""
            out.append(f'<figure class="bloc quote"><blockquote><p>{inline(str(b["citation"]).strip(), prefix)}</p></blockquote>{who}</figure>')
        elif t == "colonnes":
            cols = [c for c in (b.get("colonnes") or []) if c]
            if cols:
                inner = "".join('<div class="cols__col">' + (f'<h{lvl}>{html.escape(str(c["titre"]))}</h{lvl}>' if c.get("titre") else "")
                                + f'<div class="prose">{markdown(str(c.get("texte") or ""), prefix, where)}</div></div>' for c in cols)
                out.append(f'<div class="bloc cols cols--{len(cols)}">{inner}</div>')
        elif t == "bouton" and b.get("libelle") and b.get("lien"):
            style = "btn--green" if b.get("style") != "secondaire" else "btn--outline"
            out.append(f'<p class="bloc"><a class="btn {style}" href="{html.escape(local_url(str(b["lien"]).strip(), prefix))}">{html.escape(str(b["libelle"]))}</a></p>')
    return "\n".join(out)


# ---------------------------------------------------------------- articles
OLD_PAGES = {"": HREF["accueil"], "qui-sommes-nous": HREF["qui"], "les-groupes-de-travail": HREF["gt"],
             "manifeste-de-lassociation": HREF["manifeste"], "nos-membres": HREF["membres"],
             "nos-outils-et-referentiels": HREF["outils"], "nos-etudes-et-essais": HREF["etudes"],
             "ressources-complementaires": HREF["ressources"], "foire-aux-questions": HREF["faq"],
             "actualites": HREF["actus"], "contact": HREF["contact"], "nous-rejoindre": HREF["rejoindre"], "ecosysteme-green-it": HREF["ecosysteme"]}
articles, previews, ARTICLE_BY_SLUG = [], [], {}
NOW = datetime.now(ZoneInfo("Europe/Paris")).replace(tzinfo=None)


def is_published(meta):
    """Article programmé dont l'heure est passée : publié sans attendre la tâche des 15 minutes."""
    statut = str(meta.get("statut") or "").strip().lower()
    if statut.startswith("programm"):
        try:
            return datetime.strptime(str(meta.get("publication_programmee")), "%Y-%m-%d %H:%M") <= NOW
        except ValueError:
            return False
    return False


SLUG_FILES = {}
for f in sorted((root/"content/articles").rglob("*.md")) + sorted((root/"content/brouillons").rglob("*.md")):
    raw = f.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n?(.*)", raw, re.S)
    if not m:
        errors.append(f"{f.name} : en-tête YAML absent"); continue
    meta, body = yaml.safe_load(m.group(1)) or {}, m.group(2)
    in_published = (root/"content/articles") in f.parents
    published = (in_published and str(meta.get("statut") or "").strip().lower().startswith("publi")) or is_published(meta)
    prog = str(meta.get("publication_programmee") or "").strip()
    if published and prog:
        try:
            if datetime.strptime(prog[:16].replace("T", " "), "%Y-%m-%d %H:%M") > NOW:
                published = False   # publié dans l'éditeur, mais programmé pour plus tard
        except ValueError:
            errors.append(f"{f.name} : date de publication programmée illisible « {prog} »")
    if not published and not meta.get("apercu_token"):
        continue   # brouillon sans aperçu : rien à générer
    errs = errors if published else []   # un brouillon incomplet ne bloque pas la publication du site
    slug = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", f.stem)
    d = meta.get("date")
    d = d if isinstance(d, date) else date.fromisoformat(str(d)[:10]) if d else None
    if not d and prog:
        d = date.fromisoformat(prog[:10])
    if not d and published:
        d = first_published(f)
    for field, label in [("title", "titre"), ("summary", "résumé")]:
        if not str(meta.get(field) or "").strip():
            errs.append(f"{f.name} : {label} manquant")
    if meta.get("category") and meta["category"] not in CATEGORIES:
        errs.append(f"{f.name} : catégorie inconnue « {meta['category']} »")
    if meta.get("image") and not str(meta.get("image_alt") or "").strip():
        errs.append(f"{f.name} : l'image principale n'a pas de texte alternatif")
    for g in meta.get("gallery") or []:
        if g and g.get("src") and not str(g.get("alt") or "").strip():
            errs.append(f"{f.name} : une image complémentaire n'a pas de texte alternatif")
    for b in meta.get("blocs") or []:
        if isinstance(b, dict) and b.get("type") in ("image", "image_texte") and b.get("image") and not str(b.get("alt") or "").strip():
            errs.append(f"{f.name} : une image d'un bloc n'a pas de texte alternatif")
    author, updated = git_history(f)
    a = {**meta, "file": f.name, "slug": slug, "date": d or date.today(), "body": body,
         "title": str(meta.get("title") or "(sans titre)"), "summary": str(meta.get("summary") or ""),
         "category": meta.get("category") if meta.get("category") in CATEGORIES else "",
         "author": str(meta.get("author") or author or "Association Green IT"),
         "updated": updated if updated and d and updated > d else None}
    if published:
        if slug in SLUG_FILES:
            errors.append(f"{f.name} : même adresse que {SLUG_FILES[slug]} (actualites/{slug}.html) : renommez l'un des deux")
        SLUG_FILES[slug] = f.name
        articles.append(a)
        ARTICLE_BY_SLUG[slug] = slug
    else:
        previews.append(a)
articles.sort(key=lambda a: (a["date"], a["file"]), reverse=True)


def tag(a):
    return f'<span class="tag">{html.escape(a["category"])}</span>' if a["category"] else ""


def news_item(a, prefix, h="h3", summary=True):
    p = f'\n            <p>{html.escape(str(a["summary"]).strip())}</p>' if summary else ""
    cat = html.escape(a["category"] or NO_CAT)
    return f'''          <li class="news" data-cat="{cat}" data-year="{a["date"].year}" data-date="{a["date"].isoformat()}">
            <p class="news__meta"><time datetime="{a["date"].isoformat()}">{fr_date(a["date"])}</time>{tag(a)}</p>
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


# ---------------------------------------------------------------- équipe (Qui sommes-nous)
TEAM_FILE = root/"content/equipe.yml"
TEAM = ((yaml.safe_load(TEAM_FILE.read_text(encoding="utf-8")) or {}).get("membres") or []) if TEAM_FILE.exists() else []
COORD_INTRO = ("Au quotidien, l'équipe de coordination fait vivre l'association : elle anime les groupes "
               "de travail, accueille les nouveaux membres et fait le lien entre les projets.")


def initials(name):
    return "".join(w[0] for w in re.split(r"[\s-]+", name) if w)[:2].upper()


def team_list(group):
    items = []
    for m in TEAM:
        if not m or str(m.get("groupe") or "ca").strip().lower() != group or not str(m.get("nom") or "").strip():
            continue
        nom = html.escape(str(m["nom"]).strip())
        photo = ""
        if m.get("photo"):
            src = optimise(str(m["photo"]), 224)
            photo = '<img src="%s" alt="" width="112" height="112" loading="lazy" decoding="async">' % html.escape(local_url(src, ""))
        role = '<p class="person__role">%s</p>' % html.escape(str(m["role"]).strip()) if str(m.get("role") or "").strip() else ""
        exp = '<p class="person__exp">%s</p>' % html.escape(str(m["expertise"]).strip()) if str(m.get("expertise") or "").strip() else ""
        link = ('<a class="person__in" href="%s"><svg aria-hidden="true"><use href="#i-linkedin"/></svg>LinkedIn<span class="sr"> de %s</span></a>'
                % (html.escape(str(m["linkedin"]).strip()), nom)) if str(m.get("linkedin") or "").strip() else ""
        items.append('        <li class="person">\n          <span class="person__photo" aria-hidden="true"><span>%s</span>%s</span>\n          <h3>%s</h3>%s%s%s\n        </li>'
                     % (initials(str(m["nom"])), photo, nom, role, exp, link))
    return ('<ul class="team" role="list">\n' + "\n".join(items) + "\n      </ul>") if items else ""


def team_html(text):
    text = text.replace("<!--TEAM:ca-->", team_list("ca"))
    coord = team_list("coordination")
    section = ""
    if coord:
        section = ('<section class="step" aria-labelledby="t-coord">\n    <div class="wrap step__grid">\n      <header class="step__hd">\n'
                   '        <h2 id="t-coord">La coordination</h2>\n        <p>%s</p>\n      </header>\n      %s\n    </div>\n  </section>'
                   % (COORD_INTRO, coord))
    return text.replace("<!--TEAMSECTION:coordination-->", section)


# ---------------------------------------------------------------- pages
for src in sorted((root/"src/pages").glob("*.html")):
    text = src.read_text(encoding="utf-8")
    meta = dict(re.findall(r"(\w+)=(\S+?)(?=\s|-->)", text.split("\n", 1)[0]))
    text = text.split("\n", 1)[1]
    text = team_html(text)
    m = re.search(r"<!--NEWSLIST:(\d+)-->", text)
    if m:   # dernières actualités (accueil)
        text = text.replace(m.group(0), newslist(articles[:int(m.group(1))], "", summary=False))
    if "<!--NEWSLIST:all-->" in text:   # liste complète, avec filtres (catégorie, année, ordre)
        cats = [c for c in CATEGORIES if any(a["category"] == c for a in articles)]
        if any(not a["category"] for a in articles):
            cats.append(NO_CAT)
        years = sorted({a["date"].year for a in articles}, reverse=True)
        opt = lambda v, lbl=None: f'<option value="{html.escape(str(v))}">{html.escape(str(lbl or v))}</option>'
        filters = f'''<form class="filters" id="filtres" hidden aria-label="Filtrer les articles">
          <p class="filters__field"><label for="f-cat">Catégorie</label><select id="f-cat"><option value="">Toutes</option>{"".join(opt(c) for c in cats)}</select></p>
          <p class="filters__field"><label for="f-year">Année</label><select id="f-year"><option value="">Toutes</option>{"".join(opt(y) for y in years)}</select></p>
          <p class="filters__field"><label for="f-order">Ordre</label><select id="f-order"><option value="desc">Plus récents d'abord</option><option value="asc">Plus anciens d'abord</option></select></p>
        </form>
        <p class="filters__count" id="f-count" role="status">{len(articles)} articles</p>'''
        script = """<script>(()=>{const f=document.getElementById('filtres'),l=document.querySelector('#liste .newslist'),n=document.getElementById('f-count');if(!f||!l)return;f.hidden=false;const c=f.querySelector('#f-cat'),y=f.querySelector('#f-year'),o=f.querySelector('#f-order'),it=[...l.children];function u(){let k=0;const s=[...it].sort((a,b)=>o.value==='asc'?a.dataset.date.localeCompare(b.dataset.date):b.dataset.date.localeCompare(a.dataset.date));s.forEach(e=>{const v=(!c.value||e.dataset.cat===c.value)&&(!y.value||e.dataset.year===y.value);e.hidden=!v;if(v)k++;l.appendChild(e)});n.textContent=k?k+(k>1?' articles':' article'):'Aucun article pour ces critères'}f.addEventListener('change',u);f.addEventListener('submit',e=>e.preventDefault())})()</script>"""
        text = (text.replace("<!--NEWSLIST:all-->", filters + "\n        " + newslist(articles, ""))
                    .replace("<!--NEWSCOUNT-->", f"{len(articles)} articles")
                    .replace("<!--NEWSNAV-->", "")
                    .replace("</body>", script + "\n</body>"))
        for old in root.glob(meta["out"].replace(".html", "-*.html")):
            old.unlink()   # anciennes pages de pagination
        text, _ = finish(text, meta, "", src.name)
        (root/meta["out"]).write_text(text, encoding="utf-8")
        print(f"{meta['out']} : {len(articles)} articles, filtres {cats} {years}")
        continue
    text, n_icons = finish(text, meta, "", src.name)
    (root/meta["out"]).write_text(text, encoding="utf-8")
    print(f"{meta['out']} : {n_icons} icônes")

# ---------------------------------------------------------------- pages article
tpl = (root/"src/templates/article.html").read_text(encoding="utf-8")
outdir, prevdir = root/"actualites", root/"apercu"
for d_ in (outdir, prevdir):
    if d_.exists():
        shutil.rmtree(d_)
outdir.mkdir()
if previews:
    prevdir.mkdir()
P = "../"
for a in articles + previews:
    preview = a in previews
    where = a["file"]
    hero = ""
    if a.get("image"):
        hero = figure(str(a.get("image_alt") or ""), a["image"], None, P, where, lazy=False).replace("<figure>", '<figure class="article__img">', 1)
    sources = [s for s in (a.get("sources") or []) if s and s.get("url")]
    src_html = ""
    if sources:
        lis = "".join(f'<li><a href="{html.escape(local_url(str(s["url"]).strip(), P))}">{html.escape(str(s.get("title") or s["url"]).strip())}</a></li>' for s in sources)
        src_html = f'<section class="article__sources" aria-labelledby="t-sources"><h2 id="t-sources">Sources</h2><ul>{lis}</ul></section>'
    gallery = "".join(figure(str(g.get("alt") or ""), g["src"], g.get("caption"), P, where)
                      for g in (a.get("gallery") or []) if g and g.get("src"))
    gallery = f'<div class="article__gallery">{gallery}</div>' if gallery else ""
    updated = (f' <span class="article__upd">Mis à jour le <time datetime="{a["updated"].isoformat()}">{fr_date(a["updated"])}</time></span>'
               if a["updated"] else "")
    others = [o for o in articles if o is not a][:3]
    body_html = markdown(a["body"], P, where)
    text = (tpl.replace("{{title}}", html.escape(a["title"]))
               .replace("{{description}}", html.escape(str(a["summary"]).strip()))
               .replace("{{date_iso}}", a["date"].isoformat())
               .replace("{{date}}", fr_date(a["date"]))
               .replace("{{category}}", tag(a))
               .replace("{{summary}}", html.escape(str(a["summary"]).strip()))
               .replace("{{image}}", hero)
               .replace("{{body}}", body_html)
               .replace("{{gallery}}", blocks_html(a.get("blocs"), P, where, body_html) + gallery)
               .replace("{{updated}}", updated)
               .replace("{{author}}", html.escape(a["author"]))
               .replace("{{sources}}", src_html)
               .replace("{{related}}", newslist(others, P, summary=False)))
    if preview:
        text = (text.replace('<meta name="robots" content="noai, noimageai">', '<meta name="robots" content="noindex, nofollow, noai, noimageai">')
                    .replace('<main id="main">', '<main id="main">\n  <p class="wrap preview-banner" role="note"><strong>Aperçu</strong> : cet article n\'est pas publié. Cette page n\'est pas référencée, ne la diffusez pas.</p>', 1))
    text, _ = finish(text, {"section": "actus", "page": "article"}, P, where)
    (prevdir/f"{a['apercu_token']}.html" if preview else outdir/f"{a['slug']}.html").write_text(text, encoding="utf-8")
    if len(a["title"]) > 70:
        print(f"  avertissement : titre de plus de 70 caractères ({where})")
print(f"actualites/ : {len(articles)} articles ; apercu/ : {len(previews)} brouillon(s)")
print(f"site.css {len(css)} o")

if errors:
    print("\nERREURS — le site n'est pas publié tant qu'elles ne sont pas corrigées :", *errors, sep="\n- ")
    sys.exit(1)
