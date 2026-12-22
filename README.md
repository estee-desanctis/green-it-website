# green-it : refonte du site greenit.eco

Site statique, accessible et écoconçu de l'association GreenIT, conforme à la charte GreenIT (vert #009839, Red Hat Display) et aux principes Material 3. Les articles s'écrivent dans **Decap CMS** (libre, maintenu dans l'UE), hébergé avec le site dans `admin/` : voir `EDITER-UN-ARTICLE.md`.

| Page | Fichier généré | Source |
|---|---|---|
| Accueil | `index.html` | `src/pages/accueil.html` |
| Qui sommes-nous ? | `qui-sommes-nous.html` | `src/pages/qui-sommes-nous.html` + `content/equipe.yml` |
| L'écosystème Green IT | `ecosysteme-green-it.html` | `src/pages/ecosysteme-green-it.html` |
| Les groupes de travail | `les-groupes-de-travail.html` | `src/pages/…` |
| Manifeste de l'association | `manifeste-de-lassociation.html` | `src/pages/…` |
| Nos membres | `nos-membres.html` | `src/pages/…` |
| Nos outils et référentiels | `nos-outils-et-referentiels.html` | `src/pages/…` |
| Nos études et essais | `nos-etudes-et-essais.html` | `src/pages/…` |
| Ressources complémentaires | `ressources-complementaires.html` | `src/pages/…` |
| Foire aux questions | `foire-aux-questions.html` | `src/pages/…` |
| Actualités (liste complète, filtres par catégorie, année et ordre) | `actualites.html` | `src/pages/actualites.html` + articles |
| Nous rejoindre | `nous-rejoindre.html` | `src/pages/nous-rejoindre.html` |
| Chaque article | `actualites/<slug>.html` | `content/articles/AAAA-MM-JJ-<slug>.md` (publiés) ; brouillons dans `content/brouillons/` |
| Contact | `contact.html` | `src/pages/contact.html` |

Les mentions légales, le registre des donations, la déclaration environnementale, le plan du site et le détail des études pointent encore vers greenit.eco.

## Structure

- `content/articles/` : un fichier Markdown par article (en-tête YAML : statut, titre, date, catégorie, résumé, image, texte alternatif, images complémentaires, sources)
- `admin/` : éditeur Decap CMS (`config.yml` : champs et blocs de mise en page ; `decap/` : fichiers du logiciel, version figée)
- `outils/oauth-decap/` : relais de connexion GitHub à héberger chez Infomaniak (voir son README)
- `.pages.yml` : ancien éditeur Pages CMS, gardé jusqu'à la mise en ligne du relais (champs, encadrés colorés, images, listes Brouillons et Articles publiés, boutons Publier ou programmer / Aperçu / Repasser en brouillon)
- `outils/articles.py` : effets de ces boutons et publication des articles programmés (lancé par GitHub Actions)
- `content/auteurs.yml` : nom affiché sous « Écrit par » pour chaque compte
- `content/equipe.yml` : conseil d'administration et coordination (nom, rôle, expertise, photo, LinkedIn), modifiable dans l'éditeur > Équipe
- `src/pages/` : contenu de chaque page (1re ligne : section, page et fichier de sortie)
- `src/templates/article.html` : gabarit d'un article
- `src/partials/` : en-tête et pied de page communs
- `css/tokens.css` : charte GreenIT (Root, puis Alias Material 3) ; `css/components.css` : composants
- `assets/fonts/` : police variable Red Hat Display, graisses 400 à 900 (WOFF2, 23 Ko)
- `assets/icons/sprite.svg` : icônes (Material Symbols, réseaux sociaux, logos GreenIT et Infomaniak)
- `assets/img/` : photos, couvertures d'études, illustrations de la FAQ et des articles (WebP)
- `.github/workflows/publier.yml` : reconstruit et publie le site à chaque modification
- `.htaccess` : compression et cache pour un hébergement Apache (Infomaniak)

Les fichiers HTML de la racine, le dossier `actualites/`, `css/site.css` et `assets/img/articles/web/` (images converties en WebP) sont **générés** : ils ne sont pas versionnés.

L'auteur (« Écrit par ») et la date de dernière modification de chaque article viennent de l'historique Git : un commit dont le message contient `[technique]` ne change pas la date de modification.

## Publication

À chaque modification de la branche `main` (y compris un article publié depuis l'éditeur), GitHub Actions lance `build.py` et publie le résultat :

- sur GitHub Pages : réglage à faire une fois dans **Settings > Pages > Source : GitHub Actions** ;
- chez Infomaniak, si les secrets `FTP_SERVER`, `FTP_USERNAME`, `FTP_PASSWORD` (et éventuellement `FTP_DIR`) sont renseignés dans **Settings > Secrets and variables > Actions**.

Seuls les articles de `content/articles/` (et les programmés dont l'heure est passée) sont mis en ligne ; un brouillon avec aperçu est généré dans `apercu/<jeton>.html` (non référencé). Le workflow tourne aussi toutes les 15 minutes pour publier les articles programmés. GitHub suspend les workflows programmés d'un dépôt sans activité depuis 60 jours : il suffit alors de les réactiver dans l'onglet Actions. Si un article est incomplet (titre, résumé, catégorie ou texte alternatif manquant), la construction échoue et l'ancienne version reste en ligne.

## Travailler en local

```
pip install pyyaml pillow
python3 build.py
```

Puis ouvrir `index.html` dans un navigateur. Pour modifier une page : éditer `src/…` ou `css/…`, relancer `build.py`, committer les sources.

Chaque page n'embarque que les icônes qu'elle utilise. Pour ajouter une icône, ajouter son `<symbol id="i-…">` dans `assets/icons/sprite.svg`, puis l'appeler avec `<svg aria-hidden="true"><use href="#i-…"/></svg>`.

Règles de la charte : `CHARTE.md`. Règles du site (contenus validés, accessibilité, écoconception) : `REGLES-SITE-GREENIT.md`.

## Contrôles effectués

- Accessibilité : axe-core (WCAG 2.0, 2.1 et 2.2 AA) sans violation sur les 27 pages (11 pages et 16 articles) à 375, 768, 1024 et 1440 px ; navigation clavier avec focus visible ; espacement du texte (critère 1.4.12) et reflow à 320 px sans défilement horizontal.
- Écoconception : EcoIndex A sur toutes les pages (82 à 90) ; 34 à 111 Ko transférés ; aucune ressource tierce ; 0,6 Ko de JavaScript sur le site public ; l'éditeur ne se charge que sur `/admin/` (1,4 Mo compressé au premier passage, puis en cache), rien n'est chargé sur le site public.
