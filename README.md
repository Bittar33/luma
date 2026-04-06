# Luma - Plateforme de Commerces et d'Avis (SaaS)

**Luma** est une plateforme moderne permettant de lister des commerces professionnels (boutiques, services) et d'autoriser les utilisateurs à déposer des avis avec photos.
L'application met un point d'honneur à fournir une **UI/UX Premium ("Apple-style")** ainsi qu'une architecture technique robuste de bout en bout (Hybride Cloud).

## 🚀 Architecture Technique

Le projet repose sur une approche hybride afin de s'assurer scalabilité, sécurité et temps réel.

1. **Backend & Core (Django / Python)**
   - **Framework :** Django 4.2+ (Synchronisé avec une base de données robuste).
   - **Base de données :** PostgreSQL en production (via Amazon RDS) / SQLite en local.
   
2. **Authentification (Google Firebase)**
   - Gestion avancée des identités via **Firebase Authentication** (Google, Apple, Email).
   - Modèle utilisateur Django synchronisé via un identifiant unique `firebase_uid`.

3. **Infrastructures Cloud & Stockage (AWS)**
   - **Stockage de Fichiers :** Amazon S3 relié via Boto3 et `django-storages` pour la gestion des images (Pillow) des commerces et des avis.
   - **Compute / Hébergement :** Déploiement prévu sur AWS ECS Fargate ou Elastic Beanstalk pour haute disponibilité.

4. **Cartographie et Localisation (Google Cloud Platform)**
   - **Google Maps JavaScript API & Geocoding :** Affichage interactif des points de vente.
   - **Google Places API :** Remplissage automatique des adresses pour les commerçants.

## 📁 Structure du Projet

- `luma/` : Configuration globale du projet Django (Settings, URLs).
- `users/` : Gestion des utilisateurs (Application Django avec modèle personnalisé lié à Firebase).
- `businesses/` : Logique de gestion des entreprises, marchands, et catégories.
- `reviews/` : Gestion des avis et la soumission des photos utilisateurs.
- `templates/` : Dossier central regroupant les interfaces HTML (Design avec Tailwind CSS).
- `static/` & `media/` : Fichiers statiques et médias téléchargés.

## 🛠️ Installation et Déploiement Local

### Prérequis
- Python 3.10+
- Pip & Virtualenv (Optionnel mais recommandé)

### Étapes de lancement

1. **Cloner et accéder au dossier du projet :**
   ```bash
   cd chemin_vers_votre_dossier/luma
   ```

2. **Installer les dépendances requises :**
   ```bash
   pip install django pillow boto3 django-storages
   ```

3. **Appliquer les migrations de la base de données :**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

4. **Lancer le serveur de développement :**
   ```bash
   python manage.py runserver
   ```
5. Accéder à l'application via [http://127.0.0.1:8000](http://127.0.0.1:8000)

## 🎨 Philosophie de Design
Le front-end à implémenter (Phase 2) se base sur des composants dynamiques et responsives construits pour un rendu extrêmement fluide. Il vise les standards esthétiques les plus hauts (animations subtiles, glassmorphism, choix typographiques clairs et audacieux).
"# luma" 
"# luma" 
