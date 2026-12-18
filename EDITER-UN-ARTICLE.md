# Écrire ou modifier un article

Les actualités de greenit.eco s'écrivent dans **Pages CMS**, un éditeur en ligne. Il n'y a rien à installer et pas besoin de compte GitHub. Un article passé en « Publié » est en ligne 2 à 3 minutes après l'enregistrement.

## Pour les rédacteurs

### Se connecter

1. Un administrateur vous envoie une invitation par e-mail.
2. Ouvrez le lien reçu et connectez-vous **avec l'adresse e-mail qui a reçu l'invitation**. Vous n'avez aucun mot de passe à créer.
3. La prochaine fois, allez directement sur https://app.pagescms.org avec la même adresse.

### Écrire un article

Le menu de gauche a deux listes :
- **Brouillons** (on écrit ici) : articles en cours, et articles programmés avec leur date prévue ;
- **Articles publiés** : articles en ligne, avec leur adresse sur le site. L'icône dossier, à côté de la recherche, permet de les ranger dans des dossiers (par année, par thème…), sans effet sur leur adresse.

Dans **Brouillons**, cliquez sur **Nouvel article**. Pages CMS affiche « Nouvelle entrée » et « Créer l'entrée » : ces textes sont fixes et ne se modifient pas. « Créer l'entrée », puis « Enregistrer », sauvegarde le brouillon. Les boutons de publication apparaissent une fois l'article enregistré. Remplissez :

| Champ | Règle |
|---|---|
| Titre | 70 caractères au maximum. Il dit de quoi parle l'article. |
| Catégorie | Facultative : Évènement, Étude, Outil ou Prise de parole. Sans catégorie, l'article est rangé dans « Sans catégorie ». |
| Résumé | 2 lignes (220 caractères au maximum). Il s'affiche sous le titre et dans la liste des actualités. |
| Image principale | Facultative. Le site la convertit et l'allège automatiquement. Évitez les visuels chargés de texte. |
| Texte alternatif | Obligatoire si vous mettez une image : décrivez ce qu'elle montre ou ce qu'elle apprend. |
| Texte | Tapez **/** en début de ligne pour un titre, une liste, un tableau ou un encadré coloré. |
| Images complémentaires | Facultatives, affichées après le texte, chacune avec son texte alternatif (obligatoire) et une légende si besoin. |
| Sources | Facultatives : titre et adresse de chaque étude, article ou donnée citée. |

### Enregistrer, prévisualiser, publier

- **Créer l'entrée / Enregistrer** : l'article est enregistré **en brouillon**, rien n'apparaît sur le site. Enregistrez aussi souvent que vous voulez.
- **Aperçu sur le site** (bouton d'action de l'article) : crée une page d'aperçu non référencée. Son adresse s'affiche dans le suivi de l'action et dans la colonne « Adresse de l'aperçu » de la liste Brouillons, au bout de 2 à 3 minutes. Elle se met à jour à chaque enregistrement. Ne la diffusez pas.
- **Publier ou programmer** : enregistrez d'abord, puis cliquez sur ce bouton.
  - **Laissez la date vide** pour publier tout de suite. L'article est daté du jour, passe dans « Articles publiés » et est en ligne en 2 à 3 minutes.
  - **Saisissez une date à venir**, heure de Paris (par exemple `24/12/2026 09:30`), pour programmer la publication. L'article reste dans Brouillons, avec la date prévue affichée. Il est publié automatiquement à cette heure, avec 15 à 30 minutes de décalage au plus.
- **Repasser en brouillon** (dans « Articles publiés ») : retire l'article du site et le remet dans Brouillons.

Si une action échoue (titre ou résumé manquant, date passée…), son suivi dans Pages CMS affiche la raison en clair.

Le site affiche automatiquement :
- **sous le titre** : la date de publication et, si l'article a été modifié après sa publication, la date de la dernière modification ;
- **en bas de l'article** : « Écrit par » suivi du nom de la personne qui a créé l'article.

### Bonnes pratiques (accessibilité et sobriété)

- **Intertitres** : utilisez Titre 2, puis 3, puis 4, dans l'ordre. N'utilisez jamais du gras à la place d'un titre.
- **Couleurs** : pour mettre un passage en valeur, tapez **/** en début de ligne et choisissez un encadré : **vert** (à retenir), **gris** (aparté) ou **noir** (chiffre clé). Ce sont les seules couleurs possibles : elles respectent la charte et restent lisibles par tous.
- **Liens** : le texte du lien dit où il mène (« Lire l'étude Métaux 2026 »). Jamais « cliquez ici », jamais une adresse brute.
- **Images** : une ou deux suffisent, toujours avec un texte alternatif. Pour un graphique, donnez ses chiffres clés dans le texte alternatif ou dans l'article.
- **Vidéos** : ne les intégrez pas, mettez un lien vers YouTube.

### Si l'article n'apparaît pas

- Vérifiez que l'article est dans « Articles publiés » (sinon, cliquez sur **Publier ou programmer**), puis attendez 3 minutes.
- Le site vérifie chaque article avant de le publier. S'il manque un titre, un résumé, une catégorie ou un texte alternatif d'image, la publication est bloquée et l'ancienne version du site reste en ligne. Prévenez un administrateur : le message d'erreur est dans l'onglet **Actions** du dépôt GitHub (ligne rouge, étape « Générer les pages »).

## Pour les administrateurs

### Mise en place (une seule fois)

1. Ouvrez https://app.pagescms.org et connectez-vous avec le compte GitHub propriétaire du dépôt.
2. Installez l'application GitHub **Pages CMS** sur le dépôt `green-it-website` uniquement, puis ouvrez le projet. La configuration est lue dans `.pages.yml`.

### Inviter un membre

Dans le projet, ouvrez **Collaborators**, cliquez sur **Invite collaborator** et saisissez une ou plusieurs adresses e-mail. Le membre peut écrire et modifier les articles et les images, mais il ne peut ni changer la configuration ni inviter d'autres personnes. Pour lui retirer l'accès, supprimez-le dans **Collaborators**. Ses articles restent en ligne.

Pour faire essayer l'éditeur, invitez simplement la personne avec son adresse : l'accès est immédiat, et vous le retirez d'un clic si elle ne poursuit pas. Pages CMS n'a pas de mot de passe : la connexion se fait par un lien ou un code envoyé à l'adresse invitée, qui doit donc exister.

### Nom affiché sous les articles

Le site affiche le nom enregistré lors de la création de l'article. Pour afficher un nom plus lisible (par exemple « Estée Desanctis » au lieu d'un identifiant), ajoutez une ligne dans `content/auteurs.yml`, du type `adresse@exemple.org: Prénom Nom`.

### Corrections techniques

Une modification qui ne doit pas changer la date « Mis à jour le » (une coquille corrigée en masse, par exemple) se fait avec un message de commit contenant `[technique]`.
