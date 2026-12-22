# Écrire ou modifier un article

L'éditeur d'articles est **Decap CMS** : un logiciel libre (licence MIT), maintenu dans l'Union européenne, hébergé avec le site lui-même (`/admin/`). Il ne charge rien chez un tiers et ne s'ouvre que sur la page d'administration, jamais sur le site public.

## Pour les rédacteurs

### Se connecter

1. Ouvrez `https://estee-desanctis.github.io/green-it-website/admin/` (puis `https://greenit.eco/admin/` après la bascule).
2. Cliquez sur **Se connecter avec GitHub**. La première fois, GitHub demande d'autoriser « Éditeur GreenIT » : acceptez.
3. Il faut un compte GitHub (gratuit) **et** une invitation sur le dépôt : demandez-la à Estée.

### Écrire un article

**Articles > Nouvel article.** Les champs, de haut en bas :

- **Titre** : 70 caractères au maximum.
- **Catégorie** : facultative (Évènement, Étude, Outil, Prise de parole).
- **Résumé** : 2 lignes, affiché sous le titre et dans la liste des actualités.
- **Image principale** et son **texte alternatif** (obligatoire si l'image est là, sinon l'article n'est pas publié).
- **Texte** : barre d'outils (gras, italique, lien, intertitres 2, 3 et 4, citation, listes). Le bouton **+** insère un **encadré coloré** (vert clair, gris ou noir).
- **Blocs de mise en page** (facultatif) : ajoutés après le texte, dans l'ordre de la liste, réordonnables par glisser-déposer :
  - Texte ;
  - Image et texte côte à côte (image à gauche ou à droite) ;
  - Image seule (avec légende) ;
  - Encadré coloré ;
  - Chiffres clés (jusqu'à 4) ;
  - Citation ;
  - Colonnes (2 ou 3) ;
  - Bouton (vert ou contour).
- **Sources** : titre et adresse de chaque source citée.
- **Publication programmée** : facultative. Laissez vide pour publier tout de suite.

L'aperçu à droite montre l'article avec les styles du site.

### Enregistrer, relire, publier

1. **Enregistrer** : l'article est un brouillon. Il n'est pas en ligne.
2. Le menu **Statut** en haut passe l'article de *Brouillon* à *En relecture*, puis à *Prêt*.
3. **Publier > Publier maintenant** : l'article est en ligne 2 à 3 minutes plus tard.

L'onglet **Flux de travail** (en haut) montre tous les articles en cours, en trois colonnes : Brouillons, En relecture, Prêts.

Pour **programmer** : remplissez « Publication programmée », puis publiez. L'article reste masqué et apparaît à l'heure dite (à 15 minutes près).

Pour **retirer** un article en ligne : ouvrez-le, puis **Supprimer l'article publié**.

### Bonnes pratiques (accessibilité et sobriété)

- Intertitres dans l'ordre : Titre 2, puis 3, puis 4. Pas de titre en gras à la place.
- Le texte d'un lien dit où il mène (jamais « cliquez ici »).
- Une image apporte une information ; son texte alternatif la dit. Pas de texte dans les images.
- Images : JPEG ou PNG, elles sont converties en WebP et allégées automatiquement.
- Peu de blocs : un article sobre se lit mieux et pèse moins.

### Si l'article n'apparaît pas

Le site refuse de publier un article incomplet (titre, résumé ou texte alternatif manquant). L'erreur s'affiche dans l'onglet **Actions** du dépôt GitHub. Corrigez le champ indiqué et publiez à nouveau.

## Pour les administrateurs

### Mise en place (une seule fois)

Voir `outils/oauth-decap/README.md` : créer l'« OAuth App » GitHub, déposer le relais de connexion chez Infomaniak (sous-domaine `oauth.greenit.eco`), puis vérifier `base_url` dans `admin/config.yml`.

### Inviter un membre

Dépôt GitHub > **Settings > Collaborators > Add people**, rôle **Write**. La personne reçoit un e-mail de GitHub, accepte, puis se connecte à `/admin/`.

### Nom affiché sous les articles

« Écrit par » reprend l'auteur du premier enregistrement. Pour afficher un nom propre au lieu de l'identifiant GitHub, ajoutez une ligne dans `content/auteurs.yml`.

### Corrections techniques

Un enregistrement dont le message contient `[technique]` ne change pas la date « Mis à jour le ».
