"""Génère les pages HTML et css/site.css.

- src/pages/*.html : contenu de chaque page. 1re ligne : <!--PAGE section=… page=… out=…-->
- src/partials/header.html et footer.html : en-tête et pied de page communs
- css/site.css = tokens + composants, sans commentaires (1 seule requête CSS)
- le sprite d'icônes est intégré à chaque page, limité aux icônes qu'elle utilise
"""
from pathlib import Path
import re
root = Path(__file__).parent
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
for src in sorted((root/"src/pages").glob("*.html")):
    text = src.read_text(encoding="utf-8")
    meta = dict(re.findall(r"(\w+)=(\S+?)(?=\s|-->)", text.split("\n", 1)[0]))
    text = text.split("\n", 1)[1].replace("<!--HEADER-->", header).replace("<!--FOOTER-->", footer)
    for sec in SECTIONS:
        cur = meta["section"] == sec
        text = text.replace("{{cur:%s}}" % sec, " is-current" if cur else "")
        text = text.replace("{{sr:%s}}" % sec, '<span class="sr"> (rubrique actuelle)</span>' if cur else "")
    for key, href in HREF.items():
        text = text.replace("{{href:%s}}" % key, href)
        text = text.replace("{{page:%s}}" % key, ' aria-current="page"' if meta["page"] == key else "")
    used = set(re.findall(r'href="#((?:i|logo)-[a-z_-]+)"', text))
    sprite = '<svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true" style="display:none">' + "".join(symbols[u] for u in sorted(used) if u in symbols) + "</svg>"
    text = text.replace("<!--SPRITE-->", sprite)
    assert "{{" not in text, f"placeholder restant dans {src.name}"
    (root/meta["out"]).write_text(text, encoding="utf-8")
    print(f"{meta['out']} : {len(used)} icônes")
print(f"site.css {len(css)} o")
