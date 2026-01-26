# PARVATI INDIA - Système de Gestion des Factures

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

Un système SaaS complet pour gérer les factures de l'entreprise **PARVATI INDIA**.

🌐 Site web : [https://parvati-india.fr/](https://parvati-india.fr/)

## 📋 Fonctionnalités

- ✅ **Génération automatique de factures PDF** avec logo de l'entreprise
- ✅ **Calcul automatique de la TVA** à 20%
- ✅ **Interface web intuitive** pour créer et gérer les factures
- ✅ **Envoi par email** aux clients (SMTP sécurisé)
- ✅ **Base de données SQLite** pour le stockage des factures
- ✅ **Gestion des clients** avec leurs sites web et emails
- ✅ **Historique complet** des factures
- ✅ **API REST** pour l'intégration
- ✅ **Prêt pour le déploiement** sur Heroku ou Vercel

## 🚀 Installation

### Prérequis

- Python 3.9 ou supérieur
- pip (gestionnaire de paquets Python)

### Installation locale

1. **Cloner le repository**
```bash
git clone https://github.com/PRAFUL33290/FACTURES-PARVATI-INDIA.git
cd FACTURES-PARVATI-INDIA
```

2. **Créer un environnement virtuel**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows
```

3. **Installer les dépendances**
```bash
pip install -r requirements.txt
```

4. **Configurer les variables d'environnement**

Créez un fichier `.env` à la racine du projet :
```env
# Configuration Flask
SECRET_KEY=votre_cle_secrete_tres_longue_et_aleatoire
DEBUG=True

# Base de données
DATABASE_URI=sqlite:///invoices.db

# Configuration Email (pour l'envoi des factures)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=votre_email@gmail.com
SMTP_PASSWORD=votre_mot_de_passe_application
SENDER_EMAIL=votre_email@gmail.com
```

> ⚠️ **Important pour Gmail** : Utilisez un [mot de passe d'application](https://myaccount.google.com/apppasswords) au lieu de votre mot de passe habituel.

5. **Lancer l'application**
```bash
python app.py
```

L'application sera accessible sur `http://localhost:5000`

## 📧 Clients configurés

Les clients suivants sont pré-configurés dans l'application :

| Client | Site Web | Emails |
|--------|----------|--------|
| ASPM DANSE | [aspm-danse.com](https://www.aspm-danse.com/) | mucignatothierry@aol.com, aspm.danse33@gmail.com |
| MJC CL2V | [mjccl2v.fr](https://mjccl2v.fr/) | direction@mjccl2v.fr, secretariat@mjccl2v.fr |

## 🌍 Déploiement

### Heroku

1. Créez une application Heroku :
```bash
heroku create parvati-invoice-saas
```

2. Configurez les variables d'environnement :
```bash
heroku config:set SECRET_KEY=votre_cle_secrete
heroku config:set SMTP_SERVER=smtp.gmail.com
heroku config:set SMTP_PORT=587
heroku config:set SMTP_USERNAME=votre_email@gmail.com
heroku config:set SMTP_PASSWORD=votre_mot_de_passe
heroku config:set SENDER_EMAIL=votre_email@gmail.com
```

3. Déployez :
```bash
git push heroku main
```

### Vercel

Le fichier `vercel.json` est déjà configuré. Déployez avec :
```bash
vercel deploy
```

### GitHub Actions

Le workflow CI/CD est configuré dans `.github/workflows/deploy.yml` pour un déploiement automatique.

## 📁 Structure du projet

```
FACTURES-PARVATI-INDIA/
├── app.py                 # Application Flask principale
├── config.py              # Configuration et variables d'environnement
├── models.py              # Modèles de base de données SQLAlchemy
├── pdf_generator.py       # Génération des factures PDF
├── email_sender.py        # Envoi d'emails SMTP
├── templates/             # Templates HTML Jinja2
│   ├── base.html
│   ├── index.html
│   ├── invoices.html
│   ├── new_invoice.html
│   ├── view_invoice.html
│   ├── clients.html
│   ├── view_client.html
│   ├── new_client.html
│   ├── settings.html
│   └── error.html
├── static/
│   ├── css/
│   │   └── style.css
│   └── images/
├── requirements.txt       # Dépendances Python
├── Procfile              # Configuration Heroku
├── vercel.json           # Configuration Vercel
├── runtime.txt           # Version Python pour Heroku
├── .gitignore
└── README.md
```

## 🔒 Sécurité

- Les mots de passe et informations sensibles sont stockés dans des variables d'environnement
- La clé secrète Flask est configurable via `SECRET_KEY`
- Les connexions SMTP utilisent TLS
- Aucune information sensible n'est hardcodée dans le code source

## 📊 API REST

L'application expose une API REST pour l'intégration :

### Endpoints

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/api/invoices` | Liste toutes les factures |
| GET | `/api/invoice/<id>` | Détails d'une facture |

### Exemple de réponse

```json
{
  "id": 1,
  "invoice_number": "PARVATI-202401-0001",
  "client": {
    "id": 1,
    "name": "ASPM DANSE",
    "website": "https://www.aspm-danse.com/",
    "emails": ["mucignatothierry@aol.com", "aspm.danse33@gmail.com"]
  },
  "date": "2024-01-15",
  "description": "Cours de danse - Janvier 2024",
  "amount_ht": 500.00,
  "tva_rate": 0.20,
  "amount_tva": 100.00,
  "amount_ttc": 600.00
}
```

## 📝 Licence

Ce projet est sous licence MIT. Voir le fichier [LICENSE](LICENSE) pour plus de détails.

## 👤 Auteur

Développé pour **PARVATI INDIA**
- Site web : [https://parvati-india.fr/](https://parvati-india.fr/)

---

Made with ❤️ for PARVATI INDIA
