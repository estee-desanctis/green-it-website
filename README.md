# green-it : refonte du site greenit.eco

Version statique, accessible et écoconçue des principales pages de greenit.eco, conforme à la charte GreenIT (vert #009839, Red Hat Display) et aux principes Material 3.

| Page | Fichier |
|---|---|
| Accueil | `index.html` |
| Qui sommes-nous ? | `qui-sommes-nous.html` |
| Les groupes de travail | `les-groupes-de-travail.html` |
| Manifeste de l'association | `manifeste-de-lassociation.html` |
| Nos membres | `nos-membres.html` |
| Nos outils et référentiels | `nos-outils-et-referentiels.html` |
| Nos études et essais | `nos-etudes-et-essais.html` |
| Ressources complémentaires | `ressources-complementaires.html` |
| Foire aux questions | `foire-aux-questions.html` |
| Actualités | `actualites.html` |
| Contact | `contact.html` |

Les pages fonctionnent sans serveur : il suffit d'ouvrir `index.html` dans un navigateur. Les articles, les fiches d'étude détaillées, « Nous rejoindre », les mentions légales, le registre des donations, la déclaration environnementale et le plan du site pointent encore vers greenit.eco.

## Structure

- `src/pages/` : contenu de chaque page (1re ligne : section, page et fichier de sortie)
- `src/partials/` : en-tête et pied de page communs
- `css/tokens.css` : charte GreenIT (Root, puis Alias Material 3)
- `css/components.css` : composants
- `assets/fonts/` : police variable Red Hat Display, graisses 400 à 900 (WOFF2, 23 Ko)
- `assets/icons/sprite.svg` : icônes (Material Symbols, réseaux sociaux, logos GreenIT et Infomaniak)
- `assets/img/` : photos du CA, couvertures d'études, illustrations de la FAQ, carte des membres (WebP)
- `.htaccess` : compression et cache pour un hébergement Apache (Infomaniak)

`build.py` génère les pages `*.html` à la racine et `css/site.css`. Ces fichiers ne se modifient pas à la main, mais ils sont versionnés pour que le site fonctionne sans étape de construction.

## Modifier une page

1. Éditer `src/pages/…`, `src/partials/…` ou `css/…`
2. Lancer `python3 build.py` (Python 3, sans dépendance)
3. Committer les sources et les fichiers générés

Chaque page n'embarque que les icônes qu'elle utilise. Pour ajouter une icône, ajouter son `<symbol id="i-…">` dans `assets/icons/sprite.svg`, puis l'appeler avec `<svg><use href="#i-…"/></svg>`.

Les règles d'usage de la charte (couleurs, typographie, composants) sont dans `CHARTE.md`.

## Contrôles effectués

- Accessibilité : axe-core (WCAG 2.0, 2.1 et 2.2 AA) sans violation sur les 11 pages à 375, 768, 1024 et 1440 px ; navigation clavier avec focus visible ; espacement du texte (critère 1.4.12) et reflow à 320 px sans défilement horizontal.
- Écoconception : 3 à 11 requêtes par page, 34 à 71 Ko transférés, aucune ressource tierce, 0,6 Ko de JavaScript (menu mobile) ; EcoIndex A sur toutes les pages (82 à 90).
