<?php
/**
 * Relais OAuth GitHub pour l'éditeur Decap CMS de greenit.eco.
 * Rôle unique : échanger le code donné par GitHub contre un jeton, puis le remettre
 * à la page /admin/ qui l'a demandé. Rien n'est stocké : ni base de données, ni journal, ni cookie durable.
 *
 * Routes (voir .htaccess) : /auth  → redirige vers GitHub ; /callback → reçoit le code et répond à l'éditeur.
 * Configuration : config.php (hors dépôt), voir config.exemple.php.
 */
declare(strict_types=1);

$cfg = require __DIR__ . '/config.php';
$clientId = $cfg['client_id'] ?? '';
$secret   = $cfg['client_secret'] ?? '';
$origins  = $cfg['origines'] ?? [];          // sites autorisés à recevoir le jeton
if ($clientId === '' || $secret === '' || !$origins) {
    http_response_code(500);
    exit('Relais non configuré.');
}

header('X-Content-Type-Options: nosniff');
header('Referrer-Policy: no-referrer');
header('Cache-Control: no-store');

session_name('greenit_oauth');
session_set_cookie_params(['lifetime' => 0, 'path' => '/', 'secure' => true, 'httponly' => true, 'samesite' => 'Lax']);
session_start();

$route = trim(parse_url($_SERVER['REQUEST_URI'] ?? '/', PHP_URL_PATH) ?: '/', '/');
$self  = 'https://' . $_SERVER['HTTP_HOST'];

if ($route === 'auth') {
    $state = bin2hex(random_bytes(16));
    $_SESSION['state'] = $state;
    $scope = in_array($_GET['scope'] ?? '', ['public_repo', 'repo'], true) ? $_GET['scope'] : 'public_repo';
    header('Location: https://github.com/login/oauth/authorize?' . http_build_query([
        'client_id' => $clientId,
        'redirect_uri' => $self . '/callback',
        'scope' => $scope,
        'state' => $state,
    ]));
    exit;
}

if ($route === 'callback') {
    $ok = isset($_GET['code'], $_GET['state'], $_SESSION['state'])
          && hash_equals($_SESSION['state'], (string) $_GET['state']);
    unset($_SESSION['state']);
    $payload = ['provider' => 'github'];
    $status = 'error';
    if ($ok) {
        $ch = curl_init('https://github.com/login/oauth/access_token');
        curl_setopt_array($ch, [
            CURLOPT_POST => true,
            CURLOPT_RETURNTRANSFER => true,
            CURLOPT_TIMEOUT => 10,
            CURLOPT_HTTPHEADER => ['Accept: application/json'],
            CURLOPT_POSTFIELDS => http_build_query([
                'client_id' => $clientId,
                'client_secret' => $secret,
                'code' => (string) $_GET['code'],
                'redirect_uri' => $self . '/callback',
            ]),
        ]);
        $res = json_decode((string) curl_exec($ch), true);
        curl_close($ch);
        if (!empty($res['access_token'])) {
            $status = 'success';
            $payload['token'] = $res['access_token'];
        } else {
            $payload['message'] = 'GitHub a refusé la connexion. Réessayez.';
        }
    } else {
        $payload['message'] = 'Lien de connexion expiré ou invalide. Réessayez depuis l’éditeur.';
    }
    $msg = 'authorization:github:' . $status . ':' . json_encode($payload, JSON_UNESCAPED_SLASHES);
    header("Content-Security-Policy: default-src 'none'; script-src 'unsafe-inline'");
    ?>
<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><title>Connexion</title></head>
<body><p>Connexion en cours… Cette fenêtre va se fermer.</p>
<script>
(function () {
  var origins = <?= json_encode(array_values($origins), JSON_UNESCAPED_SLASHES) ?>;
  var msg = <?= json_encode($msg, JSON_UNESCAPED_SLASHES) ?>;
  if (!window.opener) { document.body.textContent = "Ouvrez l'éditeur, puis cliquez sur « Se connecter avec GitHub »."; return; }
  window.addEventListener("message", function (e) {
    if (origins.indexOf(e.origin) === -1) return;   // le jeton ne part que vers nos sites
    window.opener.postMessage(msg, e.origin);
  }, false);
  window.opener.postMessage("authorizing:github", "*");
})();
</script></body></html>
<?php
    exit;
}

http_response_code(404);
exit('Introuvable.');
