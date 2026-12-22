# Règles du site greenit.eco (refonte)

Ce document est la référence pour toute nouvelle page, modification ou relecture du site de l'association GreenIT. Il résume les décisions prises pendant la refonte ; il n'est pas à rediscuter à chaque demande.

## 1. Contexte

- Site de l'**association GreenIT** (greenit.eco). Interlocutrice : Estée Desanctis, vice-secrétaire. Les échanges se font en français.
- Ancien site : WordPress, hébergé chez Infomaniak.
- Nouveau site : site statique, dans le dépôt GitHub `estee-desanctis/green-it-website`. Aperçu sur https://estee-desanctis.github.io/green-it-website/
- Charte Figma : fichier `1C5U0fNMih7ljb9Uaviold`. On y trouve les composants Logo, Header (Desktop, Compact fermé et ouvert), Footer (Desktop, Mobile), Pill, Nav item et Submenu, ainsi que les variables de couleur.
- Trois exigences ne se négocient pas : **respect de la charte GreenIT**, **accessibilité RGAA / WCAG 2.2 AA**, **écoconception** (le site d'une association Green IT doit être exemplaire).

## 2. Pages refaites

| Page | Fichier |
|---|---|
| Accueil | `index.html` |
| Qui sommes-nous ? | `qui-sommes-nous.html` |
| L'écosystème Green IT (menu L'association) | `ecosysteme-green-it.html` |
| Les groupes de travail | `les-groupes-de-travail.html` |
| Manifeste de l'association | `manifeste-de-lassociation.html` |
| Nos membres | `nos-membres.html` |
| Nos outils et référentiels | `nos-outils-et-referentiels.html` |
| Nos études et essais | `nos-etudes-et-essais.html` |
| Ressources complémentaires | `ressources-complementaires.html` |
| Foire aux questions | `foire-aux-questions.html` |
| Actualités (liste avec filtres) | `actualites.html` |
| Chaque article | `actualites/<slug>.html` |
| Nous rejoindre | `nous-rejoindre.html` |
| Contact | `contact.html` |

Les pages suivantes renvoient encore vers greenit.eco : le détail de chaque étude, les mentions légales, le registre des donations, la déclaration environnementale et le plan du site.

## 3. Fonctionnement technique

- **Générateur** : `build.py`, en Python ; sa seule dépendance est PyYAML. Il lit `src/pages/*.html`, `src/templates/article.html`, `src/partials/header.html` / `footer.html` et `content/articles/*.md`, puis écrit les pages `.html`, le dossier `actualites/` et le fichier `css/site.css`.
- **Première ligne de chaque page source** : `<!--PAGE section=… page=… out=…-->`. Les sections possibles sont `asso`, `ressources`, `actus` et `contact`.
- **Repères dans les sources** :
  - `{{href:clé}}` : lien vers une page du site.
  - `{{page:clé}}` : ajoute `aria-current="page"` sur le lien de la page courante.
  - `{{cur:section}}` : marque la section active du menu.
  - `<!--SPRITE-->`, `<!--HEADER-->` et `<!--FOOTER-->` : emplacements des icônes, de l'en-tête et du pied de page.
- **Icônes** : `assets/icons/sprite.svg` contient des symboles `i-…`, issus de Material Symbols Outlined, et `logo-…`. Une page n'embarque que les icônes qu'elle utilise. On les appelle avec `<svg aria-hidden="true"><use href="#i-nom"/></svg>`.
- **Fichiers générés** : on ne les modifie jamais à la main et ils ne sont pas versionnés. On édite `src/`, `content/` ou `css/tokens.css` / `css/components.css`, on lance `python3 build.py` pour vérifier, puis on committe les sources. GitHub Actions reconstruit et publie le site.
- **`.htaccess`** : il gère la compression et le cache pour Apache (Infomaniak).
- **Mise en ligne prévue** :
  1. GitHub Pages pour l'aperçu, publié par GitHub Actions.
  2. Un sous-domaine de test chez Infomaniak, alimenté par une GitHub Action en FTP. Les identifiants vont dans les Secrets GitHub, jamais dans le code.
  3. La bascule de greenit.eco, seulement quand les articles et les redirections des anciennes adresses (`/page/` vers `page.html`) seront prêts.

## 4. Charte et design

### Couleurs : chacune a un rôle

| Rôle | Valeur | Usage |
|---|---|---|
| Secondaire | Noir `#000` | Texte, titres, bouton noir, contour des boutons secondaires. Le noir évite un site entièrement vert. |
| Action | Vert `#00812F` | Actions principales seulement, au plus un bouton vert par bloc. |
| Texte et icônes verts | `#006A28` | Icônes, sigles, petites mentions vertes sur fond blanc. |
| Marque | `#009839` | Logo et fonds sombres uniquement. **Jamais en texte sur fond blanc** (contraste de 3,78:1, insuffisant). |
| Fonds clairs | `#D9F0E1` / `#F2FAF5` | Étiquettes, bandeaux, vignettes, bloc d'aide (un par page). |
| En-tête et pied de page | fond `#292929`, accent `#14B852`, filet `#009839` | Repris du site actuel. |

Répartition visée : environ 70 % de blanc, 20 % de noir, 10 % de vert. Les valeurs sont dans `css/tokens.css`, rangées en Root puis Alias Material 3.

### Typographie

- Une seule police, **Red Hat Display**, en fichier variable WOFF2 de 23 Ko (sous-ensemble latin, graisses 400 à 900).
- Graisses utilisées : 400 pour le texte, 600 et 700 ponctuellement, 900 pour les titres.
- Un seul H1 par page. Le titre de page est très grand et serré. Il ne doit jamais couper un mot sur ordinateur : `overflow-wrap:anywhere` ne sert que de filet de sécurité sur petit écran.

### Style voulu par l'association

- **Doux et sobre**, sans aspect « généré par une IA ».
- **Pas de lignes noires épaisses** au-dessus des titres ou des listes. Les séparateurs sont fins et gris clair.
- **Pas de barre de sous-navigation** en haut de page.
- Pas de dégradés, d'ombres portées ou de cartes arrondies identiques.
- Pas de petits titres en capitales au-dessus des titres, pas de « → » ajoutée aux liens.
- Boutons : rayon de 8 px, hauteur de 48 px. Trois variantes : vert (action principale), noir (action d'association), contour (action secondaire).
- **Étapes et numérotation** seulement si le contenu est vraiment un parcours. Sinon, une colonne de gauche qui reste visible au défilement, avec titre et description, et le contenu à droite.
- Les **référentiels** sont rangés en 3 familles : Sites et applications ; Système d'information et logiciels métier ; Contenus et usages.
- La liste des **actualités** n'a pas de ligne au-dessus du premier article, seulement des séparateurs fins entre les articles.
- Les **études** sont présentées avec une vignette de couverture (WebP, 240 px de large) posée sur un fond `#D9F0E1`. Une étude sans couverture prend une icône verte sur ce même fond.
- En-tête et pied de page **identiques au site actuel**, avec le vrai logo GreenIT. Sous 1100 px, le menu passe en bouton « Menu », avec environ 0,6 Ko de JavaScript ; sans JavaScript, le menu reste affiché.

## 5. Contenus validés

- On écrit « **collectif Green IT** » pour la période d'avant l'association.
- **Qui sommes-nous**
  - Le CA est présenté en deux lignes, sans intitulés « Bureau » ni « Suppléants ».
  - 1re ligne : Renaud Heluin (Président), Auban (Trésorier), Sylvain Chery (Secrétaire).
  - 2e ligne : Raphaël Lemaire (Vice-trésorier), Estée Desanctis (Vice-secrétaire), Xavier Prize (Membre du CA), Frédéric Bordage (Fondateur du collectif, et membre du CA).
  - Photos réelles en WebP de 192 px. Chaque personne a un lien « LinkedIn » sous son bloc.
  - Une miniature de la carte des membres renvoie vers « Nos membres ».
- **Nos outils**
  - EcoIndexApp est présentée dans une fiche.
  - Le calculateur IA évalue « les usages de l'intelligence artificielle générative de votre organisation ».
  - On parle du « groupe de travail Conception Numérique Responsable (CNUMR) » et des « référentiels de bonnes pratiques ».
  - Le référentiel s'appelle **RIAG** (et non RIA).
- **Point ouvert** : le nombre de groupes de travail n'est pas cohérent sur l'ancien site (6 listés, 7 annoncés sur la page GT, 8 sur « Qui sommes-nous »). Il faut le faire confirmer avant de l'afficher.

## 5 bis. Retours de l'équipe intégrés (décembre 2026)

- **Nos outils** :
  - le RGIT s'intitule « Référentiel du numérique responsable » (mots-clés attendus) ;
  - le RIAG est rangé dans « Services numériques », car il vise les professionnels du numérique et non les utilisateurs ;
  - le REDIT est présenté comme un livre (« Découvrir le livre ») ;
  - la fiche « Actualités de l'association » renvoie vers le blog de l'asso ;
  - la fiche « Skills IA et serveur MCP GreenIT » renvoie vers github.com/cnumr/ai-assisted-sustainable-it : skills ecodesign, ecocode et audit-ecoconception, installation `npx skills@latest add cnumr/ai-assisted-sustainable-it`, serveur MCP mcp-greenit hébergé ;
  - le fil d'Ariane est réparé.
- **Qui sommes-nous** : les personnes sont mises en valeur (photo 112 px, rôle en étiquette, ligne d'expertise). L'équipe vient de `content/equipe.yml` (Pages CMS > Équipe), avec deux groupes : `ca` et `coordination`. La section « La coordination » ne s'affiche que si une personne y est rattachée. Les expertises restent à remplir par les intéressés : ne rien inventer.
- **L'écosystème Green IT** : une frise de 2004 à 2024.
  - 2004 : le collectif d'experts, avec GreenIT.fr.
  - 2011 : la communauté open source CNumR, avec ses outils et son GitHub.
  - 2014 : le Club Green IT, avec club.greenit.fr.
  - 2024 : l'association.
  - Pas d'images-logos (texte dans l'image, poids) : des icônes à la place.
- **Nom du CNumR** : on écrit « Collectif Conception Numérique Responsable » (nom de l'organisation GitHub).

## 6. Accessibilité : contrôles à refaire après chaque modification

- **axe-core** (WCAG 2.0, 2.1 et 2.2 AA, plus les bonnes pratiques) sans aucune violation, à 375, 768, 1024 et 1440 px, avec les blocs dépliables ouverts.
- Aucun **défilement horizontal**, y compris à 320 px et avec l'espacement de texte du critère 1.4.12.
- **Navigation au clavier** : contour de focus visible (au moins 2 px) sur chaque lien, bouton et `summary`. Lien d'évitement « Aller au contenu principal ».
- **Liens** : leur texte dit où ils mènent. Si plusieurs liens se ressemblent, on précise avec `<span class="sr">` (par exemple « Lire l'étude : titre »). Les blocs entièrement cliquables n'ont qu'un seul lien dans le code.
- **Images** : un `alt` explicite si l'image apporte une information, `alt=""` si elle est décorative (les vignettes d'étude, par exemple, puisque le titre est à côté). Toujours `width` et `height`.
- **Structure** : `lang="fr"`, fil d'Ariane, `aria-current="page"` sur le lien de la page courante, titres hiérarchisés sans saut de niveau.
- Les zones cliquables font au moins 24 × 24 px, sauf les liens dans le texte.

## 7. Écoconception : objectifs

- **EcoIndex A sur chaque page** (82 à 90 aujourd'hui) et moins de 100 Ko transférés par page.
- **Aucune ressource tierce** : pas de Google Fonts, pas de traceurs, pas de vidéos ni de cartes intégrées (on met un lien).
- **Peu de requêtes** : 1 fichier CSS, 1 police, des icônes intégrées à la page.
- **Images** :
  - format WebP, redimensionnées à la taille affichée, idéalement moins de 10 Ko pour une vignette ;
  - `loading="lazy"` et `decoding="async"` sous la ligne de flottaison ;
  - les images placées dans un bloc fermé (FAQ) ne se chargent qu'à l'ouverture.
- **SVG** : on optimise avec svgo avant d'ajouter au sprite (`floatPrecision 0` pour une grille de 960 unités).
- **JavaScript** : seulement s'il est indispensable, et le site doit fonctionner sans.
- **Pages légères** : on garde peu d'éléments par page et on ne multiplie pas les conteneurs inutiles.

## 8. Articles (blog)

- **Choix fait** : l'éditeur en ligne **Pages CMS** (app.pagescms.org), branché sur le dépôt GitHub, configuré dans `.pages.yml`. On a d'abord essayé Sveltia CMS, puis abandonné parce qu'il demandait un compte GitHub à chaque rédacteur. Pas de WordPress, pas de base de données, pas de serveur PHP.
- **Une seule version du site** : pas de branche d'essai (choix d'Estée : rester simple). Pour faire essayer quelqu'un, on l'invite avec sa vraie adresse et on retire l'accès s'il ne poursuit pas. Pages CMS n'a ni mot de passe ni compte fictif.
- **Comptes** :
  - les membres sont invités par e-mail dans « Collaborators » et se connectent avec cette adresse, sans compte GitHub ni mot de passe partagé ;
  - l'administration (configuration, invitations) est réservée aux comptes GitHub qui ont accès au dépôt (Estée) ;
  - `commit.identity: user` : chaque enregistrement porte le nom et l'e-mail du rédacteur.
- **Un article** = `content/articles/AAAA-MM-JJ-<slug>.md`, avec un en-tête YAML puis le texte en Markdown. Champs de l'en-tête : `statut` (Brouillon / Publié), `title`, `date`, `category`, `summary`, `image`, `image_alt`, `gallery` (`src`, `alt`, `caption`), `sources` (`title`, `url`), `legacy_url`. `settings.content.merge` garde les champs que l'éditeur n'affiche pas.
- **Publication** (choix d'Estée) :
  - **Deux dossiers, deux listes dans l'éditeur** : `content/brouillons/` (« Brouillons », où l'on crée, liste par défaut) et `content/articles/` (« Articles publiés », sous-dossiers autorisés pour ranger : un article créé là reste invisible tant qu'il n'a pas `statut: Publié`). C'est le seul moyen d'avoir une bascule brouillons / publiés, puisque Pages CMS n'a pas de filtre.
  - **Enregistrer** garde toujours l'article en brouillon. Les champs `statut`, `date`, `lien`, `apercu` et `publication_programmee` sont cachés dans le formulaire et remplis par les actions ; `lien`, `apercu` et `publication_programmee` s'affichent en colonnes dans les listes.
  - **Publier ou programmer** (dans Brouillons) : un champ date et heure, à laisser vide pour publier maintenant. Pages CMS n'a pas de champ date pour ses actions, ni de valeur par défaut « maintenant ».
    - Date vide : statut Publié, date du jour, `lien` rempli, fichier déplacé dans `content/articles/`.
    - Date à venir (`JJ/MM/AAAA HH:MM`, heure de Paris) : statut Programmé, `publication_programmee` rempli. La tâche des 15 minutes publie et déplace le fichier.
    - Date passée : refusée.
  - **Aperçu sur le site** (dans Brouillons) : page non référencée `apercu/<jeton>.html`.
  - **Repasser en brouillon** (dans Articles publiés) : ramène le fichier dans `content/brouillons/`.
  - Les actions passent par `.github/workflows/publier.yml` puis `outils/articles.py`. Leurs commits sont marqués `[technique]` et ne comptent pas comme des modifications. L'historique suit les déplacements (auteur conservé).
  - Un brouillon incomplet ne bloque pas la publication du reste du site.
- **Limites de Pages CMS** (interface non modifiable) :
  - « Nouvelle entrée » et « Créer l'entrée » ne se renomment pas, même si Estée préférerait « Sauvegarder le brouillon » ; on ne peut pas non plus changer les boutons après l'enregistrement (les actions apparaissent seulement sur un article enregistré) ;
  - pas de croix pour effacer la recherche ;
  - pas de lien cliquable dans les listes : l'adresse s'affiche en texte, à copier.
- **Catégorie facultative** : sans catégorie, l'article est rangé dans « Sans catégorie ».
- **Page article** : texte à gauche et, à partir de 1000 px, encadré « À lire aussi » collant à droite, avec 3 articles et le bouton « Toutes les actualités » ; sur mobile, cet encadré passe sous l'article.
- **Page Actualités** : la liste complète, sans pagination, avec des filtres par catégorie (dont « Sans catégorie »), par année et par ordre (plus récents d'abord par défaut). Les filtres tiennent en environ 0,7 Ko de JavaScript ; sans JavaScript, la liste reste complète.
- **Éditeur de texte** :
  - texte riche enregistré en Markdown ;
  - encadrés colorés insérés avec `/` (blocs `:::encadre vert|gris|noir … :::`, préservés tels quels) ;
  - pas d'image dans le texte : les images passent par « Images complémentaires », pour que le texte alternatif soit toujours obligatoire. Les images des anciens articles restent dans le texte.
- **Génération** : `build.py` utilise PyYAML et Pillow, plus son propre moteur Markdown (titres h2 à h4 sans saut, listes, citations, tableaux, barré, encadrés).
  - Il bloque la publication s'il manque un titre, une date, un résumé, une catégorie ou le texte alternatif d'une image.
  - Il convertit les images envoyées en WebP (1000 px au plus, qualité 65) dans `assets/img/articles/web/`.
  - Il réécrit les anciennes adresses greenit.eco vers les pages du nouveau site.
- **Auteur et dates** :
  - sous le titre : « Publié le … », puis « Mis à jour le … » si l'article a été modifié après sa publication (dernier commit sur le fichier, hors commits marqués `[technique]`) ;
  - en bas : « Écrit par … », d'après l'auteur du commit qui a créé le fichier ;
  - noms lisibles dans `content/auteurs.yml` ; les comptes techniques s'affichent « Association Green IT ».
- **Pages générées** :
  - chaque article dans `actualites/<slug>.html` ;
  - la liste complète des actualités, avec filtres ;
  - les 4 derniers articles sur l'accueil.
- **Publication** : `.github/workflows/publier.yml` (historique Git complet) construit le site à chaque modification de `main` et le publie sur GitHub Pages. Il l'envoie aussi chez Infomaniak en FTPS si les secrets `FTP_*` sont renseignés. Les fichiers générés ne sont pas versionnés.
- **Reprise de l'existant** : les 16 actualités de WordPress ont été converties. Les slugs d'origine sont conservés pour les redirections, les images sont en WebP avec des textes alternatifs réécrits, 6 titres trop longs ont été raccourcis.
- **Modèle de chaque article** :
  - un titre de 70 caractères au maximum et un résumé de 2 lignes ;
  - une seule catégorie ;
  - des images facultatives, toujours avec un texte alternatif ;
  - des intertitres ;
  - des liens explicites ;
  - les sources en fin d'article ;
  - pas de vidéo intégrée.

## 9. Méthode de travail attendue

- On travaille dans `src/` et `css/`, on reconstruit, puis on vérifie : captures desktop et mobile, axe, clavier, poids de la page.
- Pour récupérer du contenu ou des images de greenit.eco, on passe par un navigateur. Pour les images, on reprend de préférence l'image de partage (`og:image`) de la page concernée.
- On livre un zip du dépôt, ou on pousse sur GitHub seulement si on le demande.
- On réutilise les composants existants avant d'en créer de nouveaux : `btn`, `tag`, `step`, `fiche`, `reflist`, `study`, `news`, `faq`, `team` / `person`, `help`, `notice`, `article`.
