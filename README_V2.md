# 🚀 A/B Testing Platform v2.0 - Enterprise Edition

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**Plateforme d'analyse A/B Testing professionnelle** avec analyses statistiques avancées, API REST, interface web moderne, et architecture microservices prête pour la production.

---

## ✨ Nouveautés v2.0

### 🔬 Analyses Statistiques Avancées
- ✅ **Approche Bayésienne** : Probabilités directes, intervalles de crédibilité
- ✅ **Sequential Testing** : Arrêt précoce avec alpha spending (O'Brien-Fleming, Pocock)
- ✅ **CUPED** : Réduction de variance avec pré-expérimentation data
- ✅ **Expected Loss** : Analyse de décision optimale

### 🌐 API REST Professionnelle
- ✅ **FastAPI** : Performance async, documentation auto-générée
- ✅ **Authentication JWT** : Sécurité enterprise-grade
- ✅ **Endpoints complets** : Fréquentiste, Bayésien, Sequential
- ✅ **Upload CSV** : Import de données facilitée
- ✅ **Rate Limiting** : Protection anti-abus

### 💻 Interface Web Moderne
- ✅ **React Dashboard** : Design futuriste avec animations
- ✅ **Visualisations interactives** : Chart.js, graphiques temps réel
- ✅ **Dark mode** : Interface professionnelle
- ✅ **Responsive** : Mobile-first design

### 🏗️ Architecture Microservices
- ✅ **Docker & Docker Compose** : Déploiement containerisé
- ✅ **PostgreSQL** : Base de données robuste
- ✅ **Redis** : Cache haute performance + message broker
- ✅ **Celery** : Workers asynchrones pour tâches lourdes
- ✅ **Prometheus + Grafana** : Monitoring complet

---

## 📦 Structure du Projet

```
ab_testing_project/
│
├── 📁 api/
│   └── api_fastapi.py              ← API REST FastAPI
│
├── 📁 scripts/
│   ├── ab_testing_analysis.py      ← Analyse fréquentiste (classe)
│   ├── bayesian_analysis.py        ← Analyse bayésienne
│   ├── sequential_testing.py       ← Sequential testing
│   └── generate_pdf_report.py      ← Génération PDF
│
├── 📁 frontend/
│   └── dashboard.html              ← Interface React moderne
│
├── 📁 notebooks/
│   └── AB_Testing_Analysis.ipynb   ← Notebook Jupyter éducatif
│
├── 📁 data/                        ← Datasets
├── 📁 reports/                     ← Rapports générés
├── 📁 visualizations/              ← Graphiques
│
├── 🐳 Dockerfile                   ← Configuration Docker
├── 🐳 docker-compose.yml           ← Orchestration services
├── ⚙️ .env.example                 ← Variables d'environnement
├── 📋 requirements.txt             ← Dépendances Python
├── 📖 README.md                    ← Ce fichier
├── 🚀 DEPLOYMENT_GUIDE.md          ← Guide de déploiement
└── 📚 QUICK_START.md               ← Démarrage rapide

```

---

## 🎯 Fonctionnalités Principales

### 1️⃣ Analyses Statistiques Multi-Méthodes

| Méthode | Avantages | Cas d'usage |
|---------|-----------|-------------|
| **Fréquentiste** | Standard industriel, facile à interpréter | Tests A/B classiques |
| **Bayésien** | Probabilités directes, mise à jour continue | Décisions séquentielles |
| **Sequential** | Arrêt précoce, économie de ressources | Tests longs, coûteux |

### 2️⃣ API REST Complète

**Base URL** : `http://localhost:8000`

#### Endpoints Principaux :

```http
POST /auth/login
POST /test/frequentist
POST /test/bayesian
POST /sample-size/calculate
POST /data/upload
GET  /test/compare
GET  /health
```

**Documentation automatique** : `/docs` (Swagger UI)

### 3️⃣ Interface Web Futuriste

- Design cyberpunk avec néons et animations
- Tabs pour switcher entre méthodes
- Formulaires intuitifs avec validation
- Résultats visuels avec graphiques
- Responsive design (mobile, tablet, desktop)

### 4️⃣ Infrastructure Production-Ready

- **Scalabilité horizontale** : Load balancing, multi-workers
- **Haute disponibilité** : Health checks, auto-restart
- **Monitoring** : Métriques Prometheus, dashboards Grafana
- **Sécurité** : HTTPS, rate limiting, JWT auth

---

## 🚀 Démarrage Rapide

### Option 1 : Docker (Recommandé - 2 minutes)

```bash
# 1. Cloner le repo
git clone https://github.com/votre-username/ab-testing-project.git
cd ab-testing-project

# 2. Configurer l'environnement
cp .env.example .env

# 3. Lancer tous les services
docker-compose up -d

# 4. Accéder aux services
# - Frontend: http://localhost:3000
# - API: http://localhost:8000
# - API Docs: http://localhost:8000/docs
# - Grafana: http://localhost:3001
```

### Option 2 : Installation Locale (Développement)

```bash
# 1. Créer l'environnement virtuel
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. Lancer l'API
cd api
uvicorn api_fastapi:app --reload

# 4. Lancer le frontend (nouveau terminal)
cd frontend
python -m http.server 3000
```

### Option 3 : Notebook Jupyter (Apprentissage)

```bash
jupyter notebook notebooks/AB_Testing_Analysis.ipynb
```

---

## 📊 Exemples d'Utilisation

### 1. Via Interface Web

1. Ouvrir http://localhost:3000
2. Remplir les données de test
3. Choisir la méthode (Frequentist / Bayesian)
4. Cliquer "Run Analysis"
5. Voir les résultats visuels

### 2. Via API (cURL)

```bash
# Login
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username":"demo","password":"demo123"}'

# Test fréquentiste
curl -X POST "http://localhost:8000/test/frequentist" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "data": {
      "control_conversions": 17489,
      "control_trials": 145274,
      "treatment_conversions": 17264,
      "treatment_trials": 145311
    },
    "alpha": 0.05
  }'
```

### 3. Via Python (SDK)

```python
import requests

# Authentification
response = requests.post("http://localhost:8000/auth/login", json={
    "username": "demo",
    "password": "demo123"
})
token = response.json()["access_token"]

# Analyse bayésienne
response = requests.post(
    "http://localhost:8000/test/bayesian",
    headers={"Authorization": f"Bearer {token}"},
    json={
        "data": {
            "control_conversions": 17489,
            "control_trials": 145274,
            "treatment_conversions": 17264,
            "treatment_trials": 145311
        },
        "alpha_prior": 1.0,
        "beta_prior": 1.0
    }
)

results = response.json()
print(f"P(Treatment > Control) = {results['results']['probability_treatment_better']:.2%}")
```

### 4. Via Classe Python (Code)

```python
from scripts.bayesian_analysis import BayesianABTest

# Créer l'analyseur
bayesian = BayesianABTest(alpha_prior=1, beta_prior=1)

# Effectuer l'analyse
results = bayesian.analyze(
    control_conv=17489,
    control_trials=145274,
    treatment_conv=17264,
    treatment_trials=145311
)

# Visualiser
bayesian.plot_posteriors(save_path='results.png')
```

---

## 📈 Monitoring & Observabilité

### Prometheus (Métriques)

**URL** : http://localhost:9090

**Métriques disponibles** :
- `http_requests_total` : Nombre total de requêtes
- `http_request_duration_seconds` : Latence des requêtes
- `active_users` : Utilisateurs actifs
- `conversion_rate` : Taux de conversion global

### Grafana (Dashboards)

**URL** : http://localhost:3001
**Login** : admin / admin

**Dashboards pré-configurés** :
1. API Performance
2. Business Metrics
3. Infrastructure Health

---

## 🔒 Sécurité

### Bonnes Pratiques Implémentées :

- ✅ Authentication JWT avec expiration
- ✅ Rate limiting (100 req/min par IP)
- ✅ Validation des inputs (Pydantic)
- ✅ HTTPS ready (configuration SSL)
- ✅ CORS configuré
- ✅ Headers de sécurité
- ✅ Secrets en variables d'environnement

### Configuration Production :

```bash
# Générer une SECRET_KEY
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Mettre à jour .env
SECRET_KEY=votre-nouvelle-clé-générée
ENVIRONMENT=production
DEBUG=false
```

---

## 🧪 Tests

```bash
# Lancer tous les tests
pytest

# Avec couverture
pytest --cov=api --cov=scripts

# Tests d'intégration
pytest tests/integration/

# Tests de l'API
pytest tests/test_api.py -v
```

---

## 📚 Documentation Complète

| Document | Description |
|----------|-------------|
| [README.md](README.md) | Vue d'ensemble (ce fichier) |
| [QUICK_START.md](QUICK_START.md) | Démarrage en 5 minutes |
| [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) | Déploiement production |
| [API Docs](http://localhost:8000/docs) | Documentation API interactive |
| [PRESENTATION_GUIDE.md](PRESENTATION_GUIDE.md) | Guide pour présentations |

---

## 🛠️ Développement

### Workflow Git

```bash
# Créer une branche feature
git checkout -b feature/nom-feature

# Faire vos modifications
git add .
git commit -m "Description des changements"

# Push
git push origin feature/nom-feature

# Créer une Pull Request
```

### Code Quality

```bash
# Formater le code
black .

# Vérifier le style
flake8 .

# Trier les imports
isort .

# Type checking
mypy api/ scripts/
```

---

## 🤝 Contribution

Les contributions sont les bienvenues !

1. Fork le projet
2. Créer une branche feature
3. Commit vos changements
4. Push vers la branche
5. Ouvrir une Pull Request

**Guidelines** :
- Suivre PEP 8
- Ajouter des tests
- Mettre à jour la documentation
- Garder les commits atomiques

---

## 📜 Licence

Ce projet est sous licence MIT. Voir [LICENSE](LICENSE) pour plus de détails.

---

## 👥 Auteurs

- **Votre Nom** - *Développement initial* - [@votre-username](https://github.com/votre-username)

---

## 🙏 Remerciements

- [FastAPI](https://fastapi.tiangolo.com/) - Framework web moderne
- [Scipy](https://scipy.org/) - Bibliothèque statistique
- [Docker](https://www.docker.com/) - Containerisation
- Communauté Data Science & A/B Testing

---

## 📞 Support

- **Issues** : [GitHub Issues](https://github.com/votre-username/ab-testing-project/issues)
- **Email** : support@your-domain.com
- **Documentation** : [Docs complètes](https://your-domain.com/docs)

---

## 🗺️ Roadmap

### v2.1 (Q2 2024)
- [ ] Multi-Armed Bandits
- [ ] Tests multivariés (MVT)
- [ ] Export Excel/PowerPoint automatique
- [ ] Intégration Slack/Teams pour alertes

### v3.0 (Q3 2024)
- [ ] Machine Learning uplift modeling
- [ ] Real-time streaming analytics
- [ ] Dashboard builder personnalisable
- [ ] API GraphQL

---

**⭐ Si ce projet vous a été utile, n'hésitez pas à lui donner une étoile sur GitHub !**

**🚀 Happy Testing!** 🧪
