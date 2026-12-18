# Écrire ou modifier un article

Les actualités de greenit.eco s'écrivent dans un éditeur en ligne, sans rien installer. Chaque article enregistré est publié automatiquement en 2 à 3 minutes.

## Avant la première fois (5 minutes)

1. Créez un compte GitHub gratuit sur https://github.com/signup, puis demandez à un administrateur de l'association de vous ajouter à l'organisation GitHub de l'association, avec accès en écriture au dépôt `green-it-website`.
2. Créez votre clé d'accès personnelle :
   - ouvrez https://github.com/settings/personal-access-tokens/new ;
   - **Token name** : « Éditeur greenit.eco » ; **Expiration** : 1 an ;
   - **Resource owner** : l'organisation de l'association ;
   - **Repository access** : *Only select repositories*, puis `green-it-website` ;
   - **Permissions > Repository permissions > Contents** : *Read and write* ;
   - cliquez sur **Generate token** et copiez la clé (elle ne s'affiche qu'une fois).
3. Ouvrez l'éditeur : https://estee-desanctis.github.io/green-it-website/admin/ (plus tard : https://greenit.eco/admin/), choisissez **Sign In Using Access Token** et collez la clé. Votre navigateur la retient : vous n'aurez plus à la saisir sur cet ordinateur.

Ne partagez jamais votre clé. Si elle a été copiée ailleurs par erreur, supprimez-la sur https://github.com/settings/personal-access-tokens et créez-en une autre.

## Écrire un article

Dans l'éditeur, ouvrez **Articles**. La liste affiche d'abord les **brouillons** ; le filtre au-dessus de la liste permet de basculer vers les articles **publiés**. Cliquez sur **New article** (Nouvel article) et remplissez :

| Champ | Règle |
|---|---|
| Titre | 70 caractères au maximum. Il dit de quoi parle l'article. |
| Date de publication | Les articles sont classés du plus récent au plus ancien. |
| Catégorie | Une seule : Évènement, Étude, Outil ou Prise de parole. |
| Résumé | 2 lignes (220 caractères au maximum). Il s’affiche sous le titre et dans la liste des actualités. |
| Image principale | Facultative. Elle est convertie et allégée automatiquement. Évitez les visuels chargés de texte. |
| Texte alternatif | Obligatoire si vous mettez une image : décrivez ce qu'elle montre ou ce qu'elle apprend. |
| Texte | Structuré par des intertitres (Titre 2, puis Titre 3). |
| Sources | Facultatives : titre et adresse de chaque étude, article ou donnée citée. |
| Brouillon | Cochée d'office : un nouvel article est enregistré sans être publié. Décochez-la quand l'article est prêt. |

Cliquez sur **Save** (Enregistrer) aussi souvent que vous voulez : tant que la case Brouillon est cochée, rien n'apparaît sur le site. Pour publier, décochez Brouillon puis enregistrez : le site se met à jour tout seul 2 à 3 minutes plus tard.

## Bonnes pratiques (accessibilité et sobriété)

- **Intertitres** : utilisez les boutons « Titre 2 », « Titre 3 » puis « Titre 4 », dans l’ordre, jamais du gras à la place d’un titre.
- **Couleurs** : pour mettre un passage en valeur, insérez un « Encadré coloré » (bouton +) : vert clair pour un point à retenir, gris pour un aparté, noir pour un chiffre clé. Ce sont les seules couleurs possibles : elles respectent la charte et restent lisibles par tous.
- **Liens** : le texte du lien dit où il mène (« Lire l'étude Métaux 2026 »), jamais « cliquez ici » ni une adresse brute.
- **Images** : une ou deux suffisent. Chaque image a un texte alternatif. Pour un graphique, donnez ses chiffres clés dans le texte alternatif ou dans le texte de l'article.
- **Vidéos** : ne les intégrez pas ; mettez un lien vers YouTube.
- **Mise en forme** : pas de texte entièrement en gras ou en capitales, pas de couleurs.

## Si la publication échoue

Le site vérifie chaque article avant de le publier. S’il manque un titre, un résumé, une catégorie ou un texte alternatif d'image, la publication est bloquée et l'ancienne version reste en ligne. Le message d'erreur est visible dans l'onglet **Actions** du dépôt GitHub (ligne rouge > « Générer les pages »). Corrigez l'article dans l'éditeur et enregistrez à nouveau.

## Pour l'administrateur : comptes des rédacteurs

Une clé d'accès « fine-grained » ne peut viser qu'un dépôt appartenant à son propriétaire ou à une organisation dont la personne est membre. Tant que le dépôt est sur le compte personnel `estee-desanctis`, seule sa propriétaire peut s'en servir. Pour ouvrir l'éditeur à d'autres rédacteurs :

1. Créer une organisation GitHub gratuite pour l'association (https://github.com/organizations/plan), puis y transférer le dépôt (Settings > General > Transfer ownership).
2. Mettre à jour `repo:` dans `admin/config.yml` (par exemple `asso-greenit/green-it-website`).
3. Inviter chaque rédacteur dans l'organisation avec le rôle d'écriture (*Write*) sur le dépôt.

Variante sans clé à créer : le service d'authentification « Sveltia CMS Authenticator » (Cloudflare Workers, gratuit) ajoute un bouton « Se connecter avec GitHub ». Sa mise en place prend environ 15 minutes ; voir https://sveltiacms.app/docs/backends/github.
