# Rapport final — KINETRA (projet « Sport »)

## Identité
Nom retenu : **Kinetra** (propositions et charte : `docs/identite.md`). Slogan : « Votre élan, bien équipé. »

## Terminé et testé (SQLite, Python 3.13, Linux)
- 21 tests automatisés réussis : initialisation sans doublons (3 domaines, 5 marques, 15 produits, 3 par marque), liens internes, recherche, filtres, tri, inscription, connexion, déconnexion, profil, favoris, CSRF, panier, commande, stock, annulation, variantes, administration, import JSON, ajout/suppression d'image, erreurs Grok (400, 401, 403, 429, 500, timeout, réponse vide, clé absente).
- Navigateur Chromium (1366, 768 et 375 px) : pas d'erreur JavaScript ni de débordement horizontal sur les pages parcourues ; couleur du legging, 4 modes (affichage), message IA sans clé, panier, avatar, recherche dynamique, inscription, commande, administration.

## Testé avec une API Grok simulée uniquement
AI Product Translator, Sport Mirror, AI Sport Stylist. **Aucun appel réel à Grok** (pas de clé, pas d'accès).
L'affichage navigateur d'une réponse IA réussie n'a pas été testé. La synthèse vocale n'a pas été écoutée.

## Non testé
- MariaDB/MySQL et XAMPP, connexion et création de la base `sport` sur un vrai serveur.
- Installation des dépendances, `install.bat`, `start.bat` (Windows).
- Téléchargement des photos (`fetch_images.py`).

## Produits et photos
- 15 produits intégrés. **0 photo réelle** dans l'archive (sites Decathlon bloqués).
- Prix TND relevés : 6/15. Sans prix (non commandables) : KIPCORE, chaussettes Run100, Pantalon Running Dry, DOMYOS T-shirt Fitness, ROAD 100, Porte-bidon 500, ST 120, EXPL 50, Kit garde-boue.
- Références relevées : 10/15.
- DOMYOS T-shirt Fitness : modèle exact à choisir, aucune donnée.
- KIPRUN T-shirt : correspondance « 100 Dry » / « Dry+ » à confirmer.
- Stocks : inconnus (à saisir dans l'administration). Plusieurs couleurs et tailles manquent.
- Sources alternatives (Suisse, Sénégal, Grèce, France) signalées dans `product_image_report.md`.

## Écarts au cahier des charges
- Pas de Flask-SQLAlchemy, Flask-Login ni Flask-WTF (indisponibles dans l'environnement) : couche SQL paramétrée avec PyMySQL, sessions et CSRF Flask.
- CSS et icônes maison au lieu de Bootstrap.
- Bannières : illustrations originales au lieu de photographies.
- Pas d'avis ni de tri par note.
- Avatar : formes vectorielles, pas de photos de vêtements.

## À configurer
`XAI_API_KEY` dans `.env` (`GROK_MODEL=grok-4.7` préconfiguré, non testé avec une vraie clé) ; photos et prix manquants. Procédure : `README.md`.

## Intégration Grok
Fonction centrale `app/services/grok.py`, endpoint https://api.x.ai/v1/chat/completions. La clé n'est ni affichée ni journalisée.

## Archive
`Sport_Final.zip` (dossier racine `Sport/`). Architecture détaillée dans le README.
