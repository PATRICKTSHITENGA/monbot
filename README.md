# Robot Facebook Pages avec Meta Graph API

Robot Python professionnel pour gérer des Pages Facebook avec l'API officielle Meta Graph API.

Il permet de publier sur plusieurs Pages, partager une URL comme publication de Page, lire les commentaires, répondre automatiquement selon des mots-clés, programmer des publications, journaliser les actions et éviter les doublons de réponses.

## Points importants

- Ce projet cible les Pages Facebook que vous administrez, pas les profils personnels.
- Les tokens doivent être des Page Access Tokens valides.
- Les permissions Meta nécessaires dépendent de votre cas et doivent être approuvées si l'app est utilisée en production. Prévoyez notamment `pages_show_list`, `pages_read_engagement`, `pages_manage_posts` et `pages_manage_engagement`.
- Le mode `DRY_RUN=true` est activé par défaut pour éviter toute publication accidentelle.
- Utilisez seulement des réponses utiles et attendues par les utilisateurs. Évitez le spam, les réponses trompeuses et l'automatisation agressive.

Documentation officielle utile :

- [Meta Graph API](https://developers.facebook.com/docs/graph-api/)
- [Pages API](https://developers.facebook.com/docs/pages-api/)
- [Webhooks Meta](https://developers.facebook.com/docs/graph-api/webhooks/)

## Structure

```text
.
├── main.py
├── config.py
├── bot.py
├── meta_api.py
├── responses.py
├── scheduler_service.py
├── storage.py
├── webhook.py
├── logger_config.py
├── requirements.txt
├── .env.example
├── data/
│   └── scheduled_posts.example.json
└── logs/
```

## Installation

```bash
python -m venv .venv
```

Windows PowerShell :

```bash
.\.venv\Scripts\Activate.ps1
```

Linux/macOS :

```bash
source .venv/bin/activate
```

Installez les dépendances :

```bash
pip install -r requirements.txt
```

Copiez le fichier d'environnement :

```bash
copy .env.example .env
```

Sur Linux/macOS :

```bash
cp .env.example .env
```

Puis modifiez `.env` avec vos vraies Pages et vos tokens.

## Configuration `.env`

```env
GRAPH_API_VERSION=v20.0
WEBHOOK_VERIFY_TOKEN=une-valeur-secrete
META_APP_SECRET=votre-app-secret
DRY_RUN=true

PAGE_KEYS=PAGE_1,PAGE_2
PAGE_1_ID=1234567890
PAGE_1_ACCESS_TOKEN=EAAB...
PAGE_2_ID=9876543210
PAGE_2_ACCESS_TOKEN=EAAB...
```

Quand tout est validé, passez à :

```env
DRY_RUN=false
```

## Lancer le serveur

```bash
python main.py serve
```

Endpoint de santé :

```bash
curl http://localhost:5000/health
```

## Publier manuellement

```bash
python main.py publish --page PAGE_1 --message "Bonjour, voici notre nouvelle offre."
```

Avec un lien :

```bash
python main.py publish --page PAGE_1 --message "Découvrez cette page." --link "https://example.com"
```

## Partager une publication ou une URL

L'API Graph publie le partage comme un post de Page contenant un lien :

```bash
python main.py share --page PAGE_1 --url "https://www.facebook.com/..." --message "À lire."
```

## Lire les commentaires et répondre

```bash
python main.py scan-comments
```

Le serveur lancé avec `python main.py serve` exécute aussi un scan périodique selon `COMMENT_POLL_MINUTES`.

## Programmer des publications

Créez `data/scheduled_posts.json` à partir de `data/scheduled_posts.example.json`.

Format :

```json
[
  {
    "id": "promo-001",
    "page_key": "PAGE_1",
    "message": "Bonjour à tous. Découvrez notre nouvelle offre cette semaine.",
    "link": "https://example.com",
    "run_at": "2026-05-21T09:00:00Z",
    "published": false
  }
]
```

Le scheduler publie les posts arrivés à échéance et marque `published` à `true`.

## Webhooks Meta

Exposez votre serveur Flask en HTTPS, par exemple avec un tunnel de développement, puis configurez dans Meta Developers :

- Callback URL : `https://votre-domaine.com/webhook`
- Verify token : la valeur `WEBHOOK_VERIFY_TOKEN`
- Abonnement : événements de Page/feed/comment selon les produits activés pour votre app

Le serveur vérifie `X-Hub-Signature-256` si `META_APP_SECRET` est renseigné.

## Explication du code

- `config.py` charge `.env` et construit la liste des Pages.
- `meta_api.py` contient les appels HTTP vers Graph API avec `requests`.
- `bot.py` orchestre les actions : publier, partager, scanner les commentaires, répondre.
- `responses.py` détecte les mots-clés `bonjour`, `prix`, `livraison` et choisit une réponse.
- `storage.py` utilise SQLite pour mémoriser les commentaires déjà traités.
- `scheduler_service.py` utilise `schedule` pour scanner régulièrement et publier les posts planifiés.
- `webhook.py` gère la vérification et la réception des webhooks Meta.
- `logger_config.py` écrit les logs dans `logs/facebook_bot.log`.
- `main.py` fournit les commandes terminal et le serveur Flask.

## Bonnes pratiques de sécurité

- Ne partagez jamais `.env` ni vos Page Access Tokens.
- Gardez `.env` dans `.gitignore`.
- Utilisez des tokens avec le minimum de permissions nécessaires.
- Activez `META_APP_SECRET` pour vérifier les signatures webhook.
- Commencez toujours en `DRY_RUN=true`.
- Journalisez les erreurs, mais ne logguez jamais les tokens.
- Répondez uniquement aux commentaires pertinents, sur vos propres Pages.
- Ajoutez une supervision humaine pour les réponses sensibles comme prix, réclamations, santé, finance ou données personnelles.

## Conformité Facebook

Ce robot utilise l'API officielle Meta Graph API. Pour rester conforme :

- n'automatisez pas d'actions sur des profils personnels ;
- n'envoyez pas de réponses répétitives ou non sollicitées ;
- respectez les permissions validées par Meta App Review ;
- informez clairement les utilisateurs si une automatisation répond à leurs commentaires ;
- gardez une possibilité de reprise manuelle par un humain.
"# monbot" 
