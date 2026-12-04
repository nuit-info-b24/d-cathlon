# KINETRA — projet « Sport »
**Votre élan, bien équipé.** Boutique sportive avec assistants IA (Grok), Flask et MariaDB.

## Démarrage rapide : un seul fichier
Installez Python 3.10+ et XAMPP, extrayez le ZIP, puis double-cliquez sur **LANCER.bat**.
Au premier lancement il installe tout, puis ouvre `.env` : collez votre clé après `XAI_API_KEY=`, enregistrez et fermez le Bloc-notes.
Le modèle `grok-4.7` est préconfiguré (modifiable dans `.env`). Gardez la fenêtre noire ouverte pendant l'utilisation.

## Lancement détaillé (Windows + XAMPP)
Prérequis : Python 3.10+ (case « Add python.exe to PATH »), XAMPP, Internet.

1. Extraire `Sport_Final.zip`.
2. Ouvrir le dossier `Sport` dans Visual Studio Code.
3. Démarrer **MySQL** dans le panneau XAMPP.
4. Double-cliquer sur **install.bat** (crée `.env`, installe, initialise la base `sport`, tente de télécharger les photos).
5. Ouvrir `.env` et renseigner `XAI_API_KEY=` (votre clé) ; `GROK_MODEL` est préconfiguré sur `grok-4.7`.
6. Double-cliquer sur **start.bat** puis ouvrir http://127.0.0.1:5000.

**Compte administrateur** : affiché à l'installation et enregistré dans `admin_credentials.txt`.

## Si votre environnement est différent
Dans `.env` : `DATABASE_URL=mysql+pymysql://UTILISATEUR:MOTDEPASSE@localhost:PORT/sport`
(encodez les caractères spéciaux du mot de passe, ex. `@` → `%40`).

## Import manuel avec phpMyAdmin
1. http://localhost/phpmyadmin → onglet **Importer** → `schema.sql`.
2. Importer ensuite `data.sql`.
3. Relancer `install.bat` pour créer le compte administrateur.

## Photos des produits (à faire / à contrôler)
**Le ZIP ne contient aucune photo de produit** : Decathlon n'était pas accessible depuis l'environnement de développement.
Des illustrations marquées « Photo non disponible » les remplacent.
- `install.bat` lance `fetch_images.py`, qui tente de les télécharger depuis les pages sources. Le site peut refuser : ce n'est pas garanti.
- Sinon : enregistrez la photo depuis la page officielle, puis Admin → Produits → Modifier → « Ajouter une photo » (choisissez la couleur).
- Contrôlez visuellement chaque photo (`product_image_report.md`).
- Bannières : vous pouvez déposer vos photos libres de droits sous `app/static/images/banners/hero.jpg` et `app/static/images/domains/running.jpg`, `fitness.jpg`, `cycling.jpg`.

## Prix manquants
Un produit sans prix vérifié ne peut pas être commandé. Après vérification sur le site officiel, saisissez le prix dans Admin → Produits.
Le stock est « inconnu » tant qu'il n'est pas saisi ; il n'est décompté que s'il est renseigné.

## Fonctionnalités
Catalogue, recherche, filtres, tri, comparaison, Smart Product DNA, AI Product Translator, Sport Mirror,
AI Sport Stylist, Virtual Avatar, modes Simple/Expert/Accessible/Audio, couleurs, comptes, favoris,
panier, commandes (paiement à la livraison), administration et import JSON.

## Écarts par rapport au cahier des charges
- L'accès aux données utilise une petite couche SQL paramétrée (PyMySQL) au lieu de Flask-SQLAlchemy ; les sessions et le CSRF sont gérés avec Flask au lieu de Flask-Login / Flask-WTF.
- Interface en CSS et icônes SVG maison (alternative à Bootstrap).
- Pas d'avis clients ni de tri par note : aucune note vérifiable.

## Architecture
```
app/routes/     pages, boutique, authentification, IA, administration
app/models/     connexion base et requêtes catalogue
app/services/   Grok, assistants IA, images
app/templates/  interfaces       app/static/  CSS, JS, images
seed.py, seed_data.py, schema.sql, data.sql   base de données
tests/          tests automatisés
```

## Tests
`.venv\Scripts\python -m pip install pytest` puis `.venv\Scripts\python -m pytest`.
Ils utilisent une base SQLite temporaire et une API Grok simulée.
