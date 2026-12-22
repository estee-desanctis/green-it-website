# Relais de connexion de l'éditeur (Decap CMS + GitHub)

Decap CMS se connecte à GitHub avec OAuth. GitHub exige une étape côté serveur (le « secret » de l'application ne doit jamais être dans le navigateur). Ce relais fait cette seule étape : 70 lignes de PHP, sans base de données, sans journal, sans dépendance. Il tourne chez Infomaniak, en Suisse : les données restent en Europe.

## 1. Créer l'application OAuth sur GitHub (5 minutes)

1. GitHub > photo de profil > **Settings > Developer settings > OAuth Apps > New OAuth App**.
2. Remplir :
   - **Application name** : `Éditeur GreenIT`
   - **Homepage URL** : `https://greenit.eco`
   - **Authorization callback URL** : `https://oauth.greenit.eco/callback`
3. **Register application**, puis **Generate a new client secret**.
4. Notez le **Client ID** et le **Client secret**. Ne les envoyez à personne, ni par e-mail ni dans une conversation.

## 2. Déposer le relais chez Infomaniak (10 minutes)

1. Manager Infomaniak > Hébergement web > **Ajouter un site** : sous-domaine `oauth.greenit.eco`, PHP 8.1 ou plus, certificat SSL Let's Encrypt activé.
2. Par FTP ou par le gestionnaire de fichiers, déposez dans le dossier du sous-domaine :
   - `index.php`
   - `.htaccess`
   - `config.php` : copie de `config.exemple.php` où vous collez le Client ID et le Client secret.
3. Vérifiez : `https://oauth.greenit.eco/auth` doit renvoyer vers une page GitHub « Authorize Éditeur GreenIT ».

## 3. Brancher l'éditeur

Dans `admin/config.yml`, `base_url: https://oauth.greenit.eco` (déjà rempli). Si vous choisissez une autre adresse, changez-la là et dans l'OAuth App.

## Sécurité

- Le jeton GitHub n'est envoyé qu'aux sites listés dans `origines` (`config.php`).
- Un code `state` à usage unique bloque les connexions forgées.
- Le relais ne stocke rien. Le jeton reste dans le navigateur du rédacteur jusqu'à sa déconnexion.
- Pour couper tous les accès d'un coup : GitHub > OAuth App > **Revoke all user tokens**.
