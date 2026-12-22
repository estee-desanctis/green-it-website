<?php
// Copiez ce fichier en config.php SUR LE SERVEUR uniquement (jamais dans le dépôt GitHub).
return [
    'client_id'     => 'Ov23li…',            // « Client ID » de l'OAuth App GitHub
    'client_secret' => 'à coller ici',        // « Client secret » : à garder secret
    'origines'      => [                      // adresses des sites qui ont le droit d'utiliser ce relais
        'https://estee-desanctis.github.io',
        'https://greenit.eco',
        'https://www.greenit.eco',
    ],
];
