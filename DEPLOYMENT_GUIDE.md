# 🚀 GUIDE DE DÉPLOIEMENT ENTERPRISE
## Système A/B Testing Complet avec Architecture Microservices

---

## 📋 Table des Matières

1. [Architecture du Système](#architecture)
2. [Prérequis](#prerequis)
3. [Installation Locale (Développement)](#installation-locale)
4. [Déploiement Docker](#deploiement-docker)
5. [Déploiement Production (Cloud)](#deploiement-production)
6. [Configuration Avancée](#configuration-avancee)
7. [Monitoring et Observabilité](#monitoring)
8. [Sécurité](#securite)
9. [Troubleshooting](#troubleshooting)

---

## 🏗️ Architecture du Système {#architecture}

```
┌─────────────────────────────────────────────────────────────┐
│                    FRONTEND (React + Nginx)                  │
│                     Port 3000 / 80                           │
└────────────────┬────────────────────────────────────────────┘
                 │ HTTP/HTTPS
┌────────────────▼────────────────────────────────────────────┐
│                   API Gateway (FastAPI)                      │
│                        Port 8000                             │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │ Auth     │  │ A/B Test │  │ Bayesian │  │Sequential│   │
│  │ Module   │  │ Endpoint │  │ Endpoint │  │ Endpoint │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└────┬──────────────────────┬───────────────────┬────────────┘
     │                      │                   │
     │                      │                   │
┌────▼────────┐    ┌───────▼────────┐    ┌────▼──────────┐
│  PostgreSQL │    │  Redis Cache   │    │ Celery Worker │
│  (Data)     │    │  & Queue       │    │ (Async Tasks) │
│  Port 5432  │    │  Port 6379     │    │               │
└─────────────┘    └────────────────┘    └───────────────┘
                            │
                   ┌────────▼────────┐
                   │   Prometheus    │
                   │   (Metrics)     │
                   │   Port 9090     │
                   └────────┬────────┘
                            │
                   ┌────────▼────────┐
                   │    Grafana      │
                   │  (Dashboards)   │
                   │   Port 3001     │
                   └─────────────────┘
```

### Composants Principaux :

1. **Frontend** : Interface React avec design moderne
2. **API FastAPI** : Backend REST avec documentation auto-générée
3. **PostgreSQL** : Base de données relationnelle
4. **Redis** : Cache et message broker
5. **Celery** : Worker pour tâches asynchrones
6. **Prometheus** : Collecte de métriques
7. **Grafana** : Visualisation et alertes

---

## ✅ Prérequis {#prerequis}

### Développement Local :
- Python 3.11+
- pip
- virtualenv ou conda
- Git

### Déploiement Docker :
- Docker 20.10+
- Docker Compose 2.0+
- 4GB RAM minimum (8GB recommandé)
- 10GB espace disque

### Déploiement Cloud :
- Compte AWS/GCP/Azure
- kubectl (pour Kubernetes)
- Terraform (optionnel)
- domaine avec certificat SSL

---

## 💻 Installation Locale (Développement) {#installation-locale}

### Étape 1 : Cloner le Repository

```bash
git clone https://github.com/votre-username/ab-testing-project.git
cd ab-testing-project
```

### Étape 2 : Créer l'Environnement Virtuel

```bash
python -m venv venv

# Activer (Linux/Mac)
source venv/bin/activate

# Activer (Windows)
venv\Scripts\activate
```

### Étape 3 : Installer les Dépendances

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Étape 4 : Configurer les Variables d'Environnement

```bash
cp .env.example .env

# Éditer .env avec vos valeurs
nano .env  # ou vim, code, etc.
```

### Étape 5 : Lancer l'API

```bash
cd api
uvicorn api_fastapi:app --reload --host 0.0.0.0 --port 8000
```

Accès :
- **API** : http://localhost:8000
- **Documentation Swagger** : http://localhost:8000/docs
- **ReDoc** : http://localhost:8000/redoc

### Étape 6 : Lancer le Frontend

```bash
# Dans un nouveau terminal
cd frontend

# Option 1 : Serveur Python simple
python -m http.server 3000

# Option 2 : Nginx local (si installé)
nginx -c $(pwd)/nginx.conf

# Option 3 : npm serve (si Node.js installé)
npx serve -s . -p 3000
```

Accès : http://localhost:3000

---

## 🐳 Déploiement Docker {#deploiement-docker}

### Méthode Rapide (Recommandée)

```bash
# 1. Copier les variables d'environnement
cp .env.example .env

# 2. Modifier SECRET_KEY et mots de passe dans .env
nano .env

# 3. Lancer tous les services
docker-compose up -d

# 4. Vérifier les logs
docker-compose logs -f
```

### Services Disponibles :

| Service | URL | Description |
|---------|-----|-------------|
| Frontend | http://localhost:3000 | Interface utilisateur |
| API | http://localhost:8000 | API REST |
| API Docs | http://localhost:8000/docs | Documentation Swagger |
| PostgreSQL | localhost:5432 | Base de données |
| Redis | localhost:6379 | Cache & Queue |
| Prometheus | http://localhost:9090 | Métriques |
| Grafana | http://localhost:3001 | Dashboards |

### Commandes Docker Utiles :

```bash
# Démarrer les services
docker-compose up -d

# Arrêter les services
docker-compose down

# Voir les logs
docker-compose logs -f [service_name]

# Redémarrer un service
docker-compose restart [service_name]

# Reconstruire les images
docker-compose build --no-cache

# Voir le statut
docker-compose ps

# Accéder à un container
docker-compose exec api bash
docker-compose exec postgres psql -U abtesting

# Nettoyer tout
docker-compose down -v  # Attention : supprime aussi les volumes !
```

### Scaling Horizontal :

```bash
# Augmenter le nombre de workers
docker-compose up -d --scale worker=3

# Augmenter les instances API
docker-compose up -d --scale api=2
```

---

## ☁️ Déploiement Production (Cloud) {#deploiement-production}

### Option 1 : AWS EC2 avec Docker

```bash
# 1. Lancer une instance EC2
# - Type: t3.medium ou supérieur
# - OS: Ubuntu 22.04 LTS
# - Storage: 30GB+
# - Security Group: Ports 80, 443, 8000

# 2. Se connecter via SSH
ssh -i your-key.pem ubuntu@your-ec2-ip

# 3. Installer Docker
sudo apt update
sudo apt install -y docker.io docker-compose
sudo usermod -aG docker $USER
newgrp docker

# 4. Cloner le projet
git clone https://github.com/votre-username/ab-testing-project.git
cd ab-testing-project

# 5. Configurer
cp .env.example .env
nano .env  # Éditer avec valeurs production

# 6. Lancer
docker-compose -f docker-compose.prod.yml up -d

# 7. Configurer Nginx reverse proxy + SSL
sudo apt install -y nginx certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

### Option 2 : Kubernetes (Production Grade)

```bash
# 1. Créer les secrets
kubectl create secret generic ab-testing-secrets \
  --from-env-file=.env.production

# 2. Déployer
kubectl apply -f kubernetes/

# 3. Vérifier
kubectl get pods -n ab-testing
kubectl get services -n ab-testing

# 4. Accéder
kubectl port-forward svc/api-service 8000:8000 -n ab-testing
```

### Option 3 : Cloud Managed Services

#### AWS :
- **Compute** : ECS Fargate ou EKS
- **Database** : RDS PostgreSQL
- **Cache** : ElastiCache Redis
- **Load Balancer** : ALB
- **Storage** : S3
- **Monitoring** : CloudWatch

#### GCP :
- **Compute** : Cloud Run ou GKE
- **Database** : Cloud SQL
- **Cache** : Memorystore
- **Load Balancer** : Cloud Load Balancing
- **Storage** : Cloud Storage
- **Monitoring** : Cloud Monitoring

#### Azure :
- **Compute** : Container Instances ou AKS
- **Database** : Azure Database for PostgreSQL
- **Cache** : Azure Cache for Redis
- **Load Balancer** : Azure Load Balancer
- **Storage** : Blob Storage
- **Monitoring** : Azure Monitor

---

## ⚙️ Configuration Avancée {#configuration-avancee}

### Base de Données

#### Migrations (Alembic)

```bash
# Créer une migration
alembic revision --autogenerate -m "Description"

# Appliquer les migrations
alembic upgrade head

# Revenir en arrière
alembic downgrade -1
```

#### Backup PostgreSQL

```bash
# Backup
docker-compose exec postgres pg_dump -U abtesting abtesting_db > backup.sql

# Restore
docker-compose exec -T postgres psql -U abtesting abtesting_db < backup.sql
```

### Cache Redis

```bash
# Accéder au CLI Redis
docker-compose exec redis redis-cli

# Commandes utiles
> KEYS *
> GET key_name
> FLUSHALL  # ATTENTION : vide tout !
> INFO
```

### Worker Celery

```bash
# Voir les tasks
celery -A api.celery_app inspect active

# Voir les workers
celery -A api.celery_app inspect stats

# Purger la queue
celery -A api.celery_app purge
```

---

## 📊 Monitoring et Observabilité {#monitoring}

### Prometheus

**Accès** : http://localhost:9090

**Métriques disponibles** :
- Requêtes API par seconde
- Temps de réponse
- Taux d'erreur
- Utilisation CPU/RAM
- Connexions base de données

**Queries PromQL utiles** :

```promql
# Taux de requêtes par seconde
rate(http_requests_total[1m])

# P95 latency
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))

# Taux d'erreur
rate(http_requests_total{status=~"5.."}[1m])
```

### Grafana

**Accès** : http://localhost:3001
**Login** : admin / admin (à changer)

**Dashboards pré-configurés** :
1. API Performance
2. Database Metrics
3. Redis Cache
4. Business Metrics (conversions, tests, etc.)

### Logs

```bash
# Logs en temps réel
docker-compose logs -f

# Logs d'un service spécifique
docker-compose logs -f api

# Logs avec timestamp
docker-compose logs -f --timestamps

# Dernières 100 lignes
docker-compose logs --tail=100 api
```

### Health Checks

```bash
# API Health
curl http://localhost:8000/health

# Database Health
docker-compose exec postgres pg_isready

# Redis Health
docker-compose exec redis redis-cli ping
```

---

## 🔒 Sécurité {#securite}

### Checklist Production :

- [ ] Changer tous les mots de passe par défaut
- [ ] Générer une vraie SECRET_KEY (32+ caractères aléatoires)
- [ ] Activer HTTPS/SSL
- [ ] Configurer les CORS origins correctement
- [ ] Activer rate limiting
- [ ] Mettre en place un firewall (UFW, Security Groups)
- [ ] Désactiver DEBUG mode
- [ ] Utiliser des secrets managers (AWS Secrets Manager, Vault)
- [ ] Activer les logs d'audit
- [ ] Configurer les backups automatiques
- [ ] Mettre à jour régulièrement les dépendances

### Générer une SECRET_KEY :

```python
import secrets
print(secrets.token_urlsafe(32))
```

### SSL/HTTPS avec Let's Encrypt :

```bash
sudo certbot --nginx -d your-domain.com -d www.your-domain.com
```

### Rate Limiting :

Configurer dans `.env` :
```
RATE_LIMIT_PER_MINUTE=100
RATE_LIMIT_PER_HOUR=1000
```

---

## 🔧 Troubleshooting {#troubleshooting}

### Problème : L'API ne démarre pas

```bash
# Vérifier les logs
docker-compose logs api

# Vérifier les dépendances
docker-compose exec api pip list

# Reconstruire l'image
docker-compose build --no-cache api
docker-compose up -d api
```

### Problème : Base de données inaccessible

```bash
# Vérifier que PostgreSQL tourne
docker-compose ps postgres

# Tester la connexion
docker-compose exec api python -c "
from sqlalchemy import create_engine
engine = create_engine('postgresql://abtesting:password@postgres:5432/abtesting_db')
print(engine.connect())
"

# Recréer la base
docker-compose down -v
docker-compose up -d postgres
```

### Problème : Frontend ne charge pas l'API

**Vérifier CORS dans .env** :
```
CORS_ORIGINS=http://localhost:3000,https://your-domain.com
```

**Vérifier la configuration** :
```bash
# Tester l'API directement
curl http://localhost:8000/health

# Vérifier les headers CORS
curl -I http://localhost:8000/health
```

### Problème : Performances lentes

```bash
# Vérifier l'utilisation des ressources
docker stats

# Optimiser Redis
docker-compose exec redis redis-cli INFO memory

# Vérifier les requêtes SQL lentes (dans PostgreSQL)
docker-compose exec postgres psql -U abtesting -c "
SELECT query, calls, total_time
FROM pg_stat_statements
ORDER BY total_time DESC
LIMIT 10;
"

# Augmenter les ressources Docker
# Dans Docker Desktop → Settings → Resources
```

---

## 📞 Support

**Issues GitHub** : https://github.com/votre-username/ab-testing-project/issues
**Documentation API** : http://your-domain.com/docs
**Email** : support@your-domain.com

---

## 🎉 Félicitations !

Votre plateforme A/B Testing enterprise est maintenant déployée ! 🚀

**Prochaines étapes :**
1. Configurer les alertes dans Grafana
2. Mettre en place les backups automatiques
3. Configurer un CDN pour le frontend
4. Implémenter le CI/CD
5. Documenter les processus métier
