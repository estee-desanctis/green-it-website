# Charte GreenIT v2 : règles d'usage

La v1 de la charte définissait des nuances. La v2 attribue un **rôle** à chacune. Le noir devient la couleur secondaire : la page n'est plus monochrome verte, et le vert redevient un signal.

## Couleurs : 3 couleurs, 3 rôles

| Rôle | Couleur | Où | Règle |
|---|---|---|---|
| **Secondaire** | Noir `#000000` (pur, pas un gris très foncé) | Texte, titres, bouton noir (« Rejoindre l'asso », « Nous contacter »), contour des boutons secondaires, bordure du pied de page | La structure et la voix de la page |
| **Primaire** | Vert `#00812F` (primary/600) | **Uniquement les actions principales** (bouton vert « Analyser une page »…), numéros d'étapes, élément de menu actif | Si tout est vert, plus rien n'attire l'œil : au plus 1 bouton vert par fiche |
| **Marque** | Vert `#009839` (primary/500) | Logo, décor ; en texte uniquement sur fond noir (5,55:1) | Interdit en texte sur fond blanc (3,78:1) |
| Texte vert sur blanc | `#006A28` (primary/700) | Icônes, « GreenIT » du logo | 6,79:1 |
| Fond d'appel | `#D9F0E1` (primary/100) | Bloc d'aide en fin de page | 1 seul bloc par page |
| Texte secondaire | `#404040` sur blanc, `#BFBFBF` sur noir | Descriptions, formats | 10,37:1 et 11,42:1 |

Répartition visée : environ 70 % de blanc, 20 % de noir, 10 % de vert.

## Typographie

Une seule famille, Red Hat Display, et **2 graisses seulement** : 400 pour le texte, 900 pour les titres et les actions. La graisse 700 est supprimée : un fichier de moins (−14 Ko) et un contraste typographique plus franc.

| Niveau | Taille | Graisse | Interlignage | Approche (espacement) |
|---|---|---|---|---|
| Titre de page | 44 → 88 px (fluide) | 900 | 0,95 | −3,5 % |
| H2 | 24 → 32 px | 900 | 1,15 | −1,5 % |
| H3 | 20 px | 900 | 1,25 | 0 |
| Texte | 17 px | 400 | 1,65 | 0 |
| Petit texte | 14 px | 400 | | |

## Composants (Material 3, adaptés)

- **Boutons** : rayon de 8 px (et non en forme de pilule), hauteur de 48 px, contour de 2 px. Trois variantes : *vert* (action principale), *noir* (action d'association), *contour* (action secondaire).
- **Fiche** : remplace la carte arrondie. Ni fond, ni ombre, ni filet : icône, titre, description, format et action.
- **Étape** : grand numéro vert, titre H2 et description dans une colonne de gauche qui reste visible au défilement ; fiches à droite. La numérotation se justifie parce que le contenu est un vrai parcours.
- **Référentiels** : rangés en 3 familles (Sites et applications ; Système d'information et logiciels métier ; Contenus et usages). Chaque famille est une liste : sigle en vert #006A28, nom, contenu, lien. Toute la ligne est cliquable, avec un seul lien dans le code.
- **Icônes** : Material Symbols Outlined, en vert #006A28, à côté du titre, sans pastille de fond.

## À ne pas faire

- Pas de dégradé, d'ombre portée ni de cartes arrondies toutes identiques.
- Pas de petits titres en majuscules au-dessus des titres.
- Pas de flèche « → » ajoutée aux liens.
- Pas de texte en #009839 sur fond blanc.
