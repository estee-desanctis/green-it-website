"""Actions sur les articles, lancées par GitHub Actions.

  python outils/articles.py action      # bouton Pages CMS (variable PAYLOAD : JSON envoyé par Pages CMS)
  python outils/articles.py programmes  # publie les articles programmés dont l'heure est passée

Les brouillons (et articles programmés) sont dans content/brouillons/, les articles publiés dans
content/articles/ : publier déplace le fichier, repasser en brouillon le ramène. L'en-tête YAML est
mis à jour (statut, date, lien…). Le commit est fait par le workflow.
Les erreurs sont écrites en clair : elles s'affichent dans le suivi de l'action, dans Pages CMS.
"""
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import json
import os
import re
import secrets
import sys

import yaml

root = Path(__file__).resolve().parent.parent
TZ = ZoneInfo(os.environ.get("SITE_TZ", "Europe/Paris"))
DRAFTS, PUBLISHED = root/"content/brouillons", root/"content/articles"
SITE_URL = os.environ.get("SITE_URL", "https://estee-desanctis.github.io/green-it-website/").rstrip("/") + "/"


def fail(msg):
    print(f"::error::{msg}")
    sys.exit(1)


def read(path):
    raw = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n?(.*)", raw, re.S)
    if not m:
        fail(f"{path.name} : en-tête de l'article illisible.")
    return yaml.safe_load(m.group(1)) or {}, m.group(2)


def write(path, meta, body):
    head = yaml.safe_dump(meta, allow_unicode=True, sort_keys=False, width=1000)
    path.write_text(f"---\n{head}---\n{body}", encoding="utf-8")


def slug(path):
    return re.sub(r"^\d{4}-\d{2}-\d{2}-", "", path.stem)


def check_complete(meta, name):
    missing = [label for key, label in [("title", "le titre"), ("summary", "le résumé")] if not str(meta.get(key) or "").strip()]
    if meta.get("image") and not str(meta.get("image_alt") or "").strip():
        missing.append("le texte alternatif de l'image principale")
    if missing:
        fail(f"« {meta.get('title') or name} » ne peut pas être publié : il manque {', '.join(missing)}.")


def publish(meta, path, when):
    meta["statut"] = "Publié"
    meta["date"] = when.strftime("%Y-%m-%d")
    meta.pop("publication_programmee", None)
    meta.pop("apercu", None)
    meta.pop("apercu_token", None)
    meta["lien"] = f"{SITE_URL}actualites/{slug(path)}.html"


def move(path, folder):
    """Déplace l'article dans folder (sauf s'il y est déjà, sous-dossier compris) ; renvoie le nouveau chemin."""
    if folder in path.parents:
        return path
    target = folder/path.name
    if target.exists():
        fail(f"Un article nommé {path.name} existe déjà dans {folder.relative_to(root)} : renommez celui-ci puis réessayez.")
    folder.mkdir(parents=True, exist_ok=True)
    path.rename(target)
    return target


def parse_when(text, now):
    text = (text or "").strip()
    if not text or text.lower() in ("maintenant", "now"):
        return now
    m = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})(?:\s+(?:à\s+)?(\d{1,2})[h:](\d{2})?)?", text)
    if not m:
        fail(f"Date « {text} » non comprise. Écrivez-la ainsi : 24/12/2026 09:30")
    d, mo, y, h, mi = m.groups()
    try:
        return datetime(int(y), int(mo), int(d), int(h or 9), int(mi or 0), tzinfo=TZ)
    except ValueError:
        fail(f"La date « {text} » n'existe pas.")


def action():
    payload = json.loads(os.environ.get("PAYLOAD") or "{}")
    name = payload.get("action", {}).get("name") if isinstance(payload.get("action"), dict) else payload.get("action")
    ref = str((payload.get("repository") or {}).get("ref") or "main").replace("refs/heads/", "")
    if ref != "main":
        fail(f"Les boutons de publication ne fonctionnent que sur la branche main (branche actuelle : « {ref} »).")
    ctx = payload.get("context") or {}
    rel = ctx.get("path") or ""
    path = (root/rel).resolve()
    if not rel.endswith(".md") or not ({DRAFTS, PUBLISHED} & set(path.parents)) or not path.exists():
        fail("Cette action se lance depuis un article enregistré.")
    meta, body = read(path)
    now = datetime.now(TZ)
    if name in ("publier", "programmer"):
        when = parse_when((payload.get("inputs") or {}).get("quand"), now)
        if (now - when).total_seconds() > 120:
            fail(f"La date choisie ({when:%d/%m/%Y %H:%M}) est passée : laissez le champ vide pour publier maintenant, ou choisissez une date à venir.")
        check_complete(meta, path.name)
        if when <= now.replace(second=59):   # maintenant (ou dans la minute) : publication immédiate
            publish(meta, path, now)
            path = move(path, PUBLISHED)
            msg = f"« {meta['title']} » est publié. Il sera en ligne dans 2 à 3 minutes : {meta['lien']}"
        else:
            meta["statut"] = "Programmé"
            meta["publication_programmee"] = when.strftime("%Y-%m-%d %H:%M")
            meta["date"] = when.strftime("%Y-%m-%d")
            meta.pop("lien", None)
            path = move(path, DRAFTS)
            msg = f"« {meta['title']} » sera publié le {when:%d/%m/%Y à %H:%M} (heure de Paris)."
    elif name == "depublier":
        meta["statut"] = "Brouillon"
        meta.pop("publication_programmee", None)
        meta.pop("lien", None)
        path = move(path, DRAFTS)
        msg = f"« {meta.get('title')} » est repassé en brouillon et retiré du site."
    elif name == "apercu":
        if PUBLISHED in path.parents:
            fail(f"« {meta.get('title')} » est déjà publié : il est visible à l'adresse {meta.get('lien')}")
        meta.setdefault("apercu_token", secrets.token_hex(8))
        meta["apercu"] = f"{SITE_URL}apercu/{meta['apercu_token']}.html"
        msg = f"Aperçu prêt dans 2 à 3 minutes (adresse non référencée, à ne pas diffuser) : {meta['apercu']}"
    else:
        fail(f"Action inconnue : {name}")
    write(path, meta, body)
    print(msg)
    with open(os.environ.get("GITHUB_STEP_SUMMARY", os.devnull), "a", encoding="utf-8") as f:
        f.write(msg + "\n")


def programmes():
    """Publie les articles programmés dont l'heure est passée.
    Deux cas : statut « Programmé » (bouton Pages CMS), ou article publié dans Decap CMS avec une
    « publication programmée » : on fixe sa date et on retire le champ, ce qui déclenche la mise en ligne."""
    now = datetime.now(TZ)
    done = []
    for path in sorted(DRAFTS.rglob("*.md")) + sorted(PUBLISHED.rglob("*.md")):
        meta, body = read(path)
        prog = str(meta.get("publication_programmee") or "").strip()
        if not prog:
            continue
        try:
            when = datetime.strptime(prog[:16].replace("T", " "), "%Y-%m-%d %H:%M").replace(tzinfo=TZ)
        except ValueError:
            continue
        if when > now:
            continue
        if meta.get("statut") == "Programmé":
            publish(meta, path, when)
            write(move(path, PUBLISHED), meta, body)
        elif PUBLISHED in path.parents:
            meta["date"] = when.strftime("%Y-%m-%d")
            meta.pop("publication_programmee", None)
            write(path, meta, body)
        else:
            continue
        done.append(meta.get("title"))
    print("Publiés : " + ", ".join(done) if done else "Aucun article à publier.")


if __name__ == "__main__":
    {"action": action, "programmes": programmes}[sys.argv[1]]()
