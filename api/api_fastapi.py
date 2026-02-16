"""
API REST FastAPI pour A/B Testing
==================================
API professionnelle avec authentification, validation, et documentation auto
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
import io
import jwt
import hashlib
from enum import Enum

# Configuration
SECRET_KEY = "your-secret-key-change-in-production"  # À changer en production
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Initialisation de l'application
app = FastAPI(
    title="A/B Testing API",
    description="API professionnelle pour analyses A/B Testing avec méthodes fréquentistes et bayésiennes",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En production, spécifier les origines exactes
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Sécurité
security = HTTPBearer()


# ============================================================================
# MODÈLES PYDANTIC (Schémas de données)
# ============================================================================

class TestType(str, Enum):
    """Types de tests disponibles"""
    FREQUENTIST = "frequentist"
    BAYESIAN = "bayesian"
    SEQUENTIAL = "sequential"


class ABTestData(BaseModel):
    """Données pour un test A/B"""
    control_conversions: int = Field(..., ge=0, description="Nombre de conversions dans le groupe control")
    control_trials: int = Field(..., gt=0, description="Nombre total d'utilisateurs dans control")
    treatment_conversions: int = Field(..., ge=0, description="Nombre de conversions dans treatment")
    treatment_trials: int = Field(..., gt=0, description="Nombre total d'utilisateurs dans treatment")
    
    @validator('control_conversions')
    def validate_control_conversions(cls, v, values):
        if 'control_trials' in values and v > values['control_trials']:
            raise ValueError('control_conversions ne peut pas dépasser control_trials')
        return v
    
    @validator('treatment_conversions')
    def validate_treatment_conversions(cls, v, values):
        if 'treatment_trials' in values and v > values['treatment_trials']:
            raise ValueError('treatment_conversions ne peut pas dépasser treatment_trials')
        return v
    
    class Config:
        schema_extra = {
            "example": {
                "control_conversions": 17489,
                "control_trials": 145274,
                "treatment_conversions": 17264,
                "treatment_trials": 145311
            }
        }


class FrequentistTestRequest(BaseModel):
    """Requête pour test fréquentiste"""
    data: ABTestData
    alpha: float = Field(0.05, ge=0.001, le=0.5, description="Seuil de significativité")
    
    class Config:
        schema_extra = {
            "example": {
                "data": {
                    "control_conversions": 17489,
                    "control_trials": 145274,
                    "treatment_conversions": 17264,
                    "treatment_trials": 145311
                },
                "alpha": 0.05
            }
        }


class BayesianTestRequest(BaseModel):
    """Requête pour test bayésien"""
    data: ABTestData
    alpha_prior: float = Field(1.0, gt=0, description="Paramètre alpha du prior Beta")
    beta_prior: float = Field(1.0, gt=0, description="Paramètre beta du prior Beta")
    
    class Config:
        schema_extra = {
            "example": {
                "data": {
                    "control_conversions": 17489,
                    "control_trials": 145274,
                    "treatment_conversions": 17264,
                    "treatment_trials": 145311
                },
                "alpha_prior": 1.0,
                "beta_prior": 1.0
            }
        }


class SampleSizeRequest(BaseModel):
    """Requête pour calcul de taille d'échantillon"""
    baseline_rate: float = Field(..., gt=0, lt=1, description="Taux de conversion de base")
    mde: float = Field(..., gt=0, lt=1, description="Minimum Detectable Effect")
    alpha: float = Field(0.05, ge=0.001, le=0.5, description="Seuil de significativité")
    power: float = Field(0.80, gt=0, lt=1, description="Puissance statistique (1-β)")
    
    class Config:
        schema_extra = {
            "example": {
                "baseline_rate": 0.12,
                "mde": 0.02,
                "alpha": 0.05,
                "power": 0.80
            }
        }


class UserCredentials(BaseModel):
    """Credentials utilisateur"""
    username: str
    password: str


class Token(BaseModel):
    """Token JWT"""
    access_token: str
    token_type: str


# ============================================================================
# FONCTIONS UTILITAIRES
# ============================================================================

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Crée un token JWT"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Vérifie le token JWT"""
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token invalide"
            )
        return username
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token expiré"
        )
    except jwt.JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token invalide"
        )


def calculate_z_test(control_conv, control_n, treatment_conv, treatment_n, alpha=0.05):
    """Effectue un Z-test pour proportions"""
    from scipy import stats
    
    p_control = control_conv / control_n
    p_treatment = treatment_conv / treatment_n
    
    # Pooled proportion
    p_pool = (control_conv + treatment_conv) / (control_n + treatment_n)
    se_pool = np.sqrt(p_pool * (1 - p_pool) * (1/control_n + 1/treatment_n))
    
    # Z-statistic
    if se_pool == 0:
        z_stat = 0
        p_value = 1.0
    else:
        z_stat = (p_treatment - p_control) / se_pool
        p_value = 2 * (1 - stats.norm.cdf(abs(z_stat)))
    
    # Confidence interval
    se_diff = np.sqrt(p_control*(1-p_control)/control_n + 
                      p_treatment*(1-p_treatment)/treatment_n)
    ci_low = (p_treatment - p_control) - 1.96 * se_diff
    ci_high = (p_treatment - p_control) + 1.96 * se_diff
    
    significant = p_value < alpha
    
    return {
        "control_rate": p_control,
        "treatment_rate": p_treatment,
        "difference_absolute": p_treatment - p_control,
        "difference_relative": (p_treatment - p_control) / p_control if p_control > 0 else 0,
        "z_statistic": z_stat,
        "p_value": p_value,
        "confidence_interval": {
            "lower": ci_low,
            "upper": ci_high,
            "level": 0.95
        },
        "significant": significant,
        "alpha": alpha
    }


def calculate_bayesian(control_conv, control_n, treatment_conv, treatment_n, 
                       alpha_prior=1, beta_prior=1):
    """Effectue une analyse bayésienne"""
    from scipy import stats
    
    # Posteriors
    alpha_c = alpha_prior + control_conv
    beta_c = beta_prior + (control_n - control_conv)
    alpha_t = alpha_prior + treatment_conv
    beta_t = beta_prior + (treatment_n - treatment_conv)
    
    # Moyennes postérieures
    mean_control = alpha_c / (alpha_c + beta_c)
    mean_treatment = alpha_t / (alpha_t + beta_t)
    
    # Intervalles de crédibilité
    ci_control = stats.beta.interval(0.95, alpha_c, beta_c)
    ci_treatment = stats.beta.interval(0.95, alpha_t, beta_t)
    
    # Probabilité que treatment > control (Monte Carlo)
    n_samples = 100000
    theta_c = np.random.beta(alpha_c, beta_c, n_samples)
    theta_t = np.random.beta(alpha_t, beta_t, n_samples)
    prob_treatment_better = np.mean(theta_t > theta_c)
    
    # Expected loss
    loss_treatment = np.mean(np.maximum(0, theta_c - theta_t))
    loss_control = np.mean(np.maximum(0, theta_t - theta_c))
    
    return {
        "control": {
            "mean": mean_control,
            "credible_interval": {
                "lower": ci_control[0],
                "upper": ci_control[1],
                "level": 0.95
            },
            "posterior": {
                "alpha": alpha_c,
                "beta": beta_c
            }
        },
        "treatment": {
            "mean": mean_treatment,
            "credible_interval": {
                "lower": ci_treatment[0],
                "upper": ci_treatment[1],
                "level": 0.95
            },
            "posterior": {
                "alpha": alpha_t,
                "beta": beta_t
            }
        },
        "probability_treatment_better": prob_treatment_better,
        "expected_loss": {
            "if_choose_treatment": loss_treatment,
            "if_choose_control": loss_control
        },
        "lift_relative": (mean_treatment - mean_control) / mean_control if mean_control > 0 else 0
    }


def calculate_sample_size(baseline_rate, mde, alpha=0.05, power=0.80):
    """Calcule la taille d'échantillon nécessaire"""
    from scipy.stats import norm
    
    p1 = baseline_rate
    p2 = baseline_rate + mde
    
    z_alpha = norm.ppf(1 - alpha/2)
    z_beta = norm.ppf(power)
    p_avg = (p1 + p2) / 2
    
    n = ((z_alpha * np.sqrt(2 * p_avg * (1 - p_avg)) + 
          z_beta * np.sqrt(p1 * (1-p1) + p2 * (1-p2))) / (p2 - p1)) ** 2
    
    n = int(np.ceil(n))
    
    return {
        "sample_size_per_group": n,
        "total_sample_size": n * 2,
        "parameters": {
            "baseline_rate": baseline_rate,
            "target_rate": p2,
            "mde": mde,
            "alpha": alpha,
            "power": power
        }
    }


# ============================================================================
# ENDPOINTS API
# ============================================================================

@app.get("/", tags=["Root"])
async def root():
    """Endpoint racine"""
    return {
        "message": "A/B Testing API v2.0",
        "documentation": "/docs",
        "health": "/health"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "2.0.0"
    }


@app.post("/auth/login", response_model=Token, tags=["Authentication"])
async def login(credentials: UserCredentials):
    """
    Authentification utilisateur (simplifié pour demo)
    En production: utiliser une vraie base de données avec mots de passe hashés
    """
    # Validation simplifiée (REMPLACER en production)
    if credentials.username == "demo" and credentials.password == "demo123":
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": credentials.username},
            expires_delta=access_token_expires
        )
        return {"access_token": access_token, "token_type": "bearer"}
    
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Identifiants incorrects"
    )


@app.post("/test/frequentist", tags=["A/B Tests"], dependencies=[Depends(verify_token)])
async def frequentist_test(request: FrequentistTestRequest):
    """
    Effectue un test A/B fréquentiste (Z-test)
    
    - **control_conversions**: Nombre de conversions dans le groupe control
    - **control_trials**: Nombre total d'utilisateurs dans control
    - **treatment_conversions**: Nombre de conversions dans treatment
    - **treatment_trials**: Nombre total d'utilisateurs dans treatment
    - **alpha**: Seuil de significativité (défaut: 0.05)
    
    Retourne:
    - Taux de conversion par groupe
    - Z-statistic et p-value
    - Intervalle de confiance à 95%
    - Décision (significatif ou non)
    """
    try:
        data = request.data
        result = calculate_z_test(
            data.control_conversions,
            data.control_trials,
            data.treatment_conversions,
            data.treatment_trials,
            request.alpha
        )
        
        return {
            "status": "success",
            "test_type": "frequentist",
            "timestamp": datetime.utcnow().isoformat(),
            "results": result
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/test/bayesian", tags=["A/B Tests"], dependencies=[Depends(verify_token)])
async def bayesian_test(request: BayesianTestRequest):
    """
    Effectue un test A/B bayésien
    
    - **alpha_prior**: Paramètre α du prior Beta (défaut: 1 = uniforme)
    - **beta_prior**: Paramètre β du prior Beta (défaut: 1 = uniforme)
    
    Retourne:
    - Distributions postérieures
    - Probabilité que treatment > control
    - Expected loss pour chaque décision
    - Intervalles de crédibilité
    """
    try:
        data = request.data
        result = calculate_bayesian(
            data.control_conversions,
            data.control_trials,
            data.treatment_conversions,
            data.treatment_trials,
            request.alpha_prior,
            request.beta_prior
        )
        
        return {
            "status": "success",
            "test_type": "bayesian",
            "timestamp": datetime.utcnow().isoformat(),
            "results": result
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/sample-size/calculate", tags=["Sample Size"], dependencies=[Depends(verify_token)])
async def calculate_sample_size_endpoint(request: SampleSizeRequest):
    """
    Calcule la taille d'échantillon nécessaire
    
    - **baseline_rate**: Taux de conversion de base
    - **mde**: Minimum Detectable Effect (différence minimale à détecter)
    - **alpha**: Seuil de significativité
    - **power**: Puissance statistique (1-β)
    
    Retourne:
    - Taille nécessaire par groupe
    - Taille totale
    - Paramètres utilisés
    """
    try:
        result = calculate_sample_size(
            request.baseline_rate,
            request.mde,
            request.alpha,
            request.power
        )
        
        return {
            "status": "success",
            "timestamp": datetime.utcnow().isoformat(),
            "results": result
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/data/upload", tags=["Data Upload"], dependencies=[Depends(verify_token)])
async def upload_csv_data(file: UploadFile = File(...)):
    """
    Upload un fichier CSV avec données A/B test
    
    Format attendu du CSV:
    - Colonnes: user_id, group, converted
    - group: 'control' ou 'treatment'
    - converted: 0 ou 1
    
    Retourne:
    - Statistiques descriptives
    - Données agrégées par groupe
    """
    try:
        # Lire le CSV
        contents = await file.read()
        df = pd.read_csv(io.BytesIO(contents))
        
        # Validation
        required_columns = ['group', 'converted']
        if not all(col in df.columns for col in required_columns):
            raise HTTPException(
                status_code=400,
                detail=f"Le CSV doit contenir les colonnes: {required_columns}"
            )
        
        # Agrégation
        stats = df.groupby('group')['converted'].agg([
            ('conversions', 'sum'),
            ('trials', 'count'),
            ('rate', 'mean')
        ]).to_dict('index')
        
        return {
            "status": "success",
            "filename": file.filename,
            "timestamp": datetime.utcnow().isoformat(),
            "total_rows": len(df),
            "statistics": stats
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/test/compare", tags=["A/B Tests"], dependencies=[Depends(verify_token)])
async def compare_all_methods(
    control_conversions: int,
    control_trials: int,
    treatment_conversions: int,
    treatment_trials: int
):
    """
    Compare les résultats des méthodes fréquentiste et bayésienne
    
    Utile pour voir les différences d'interprétation entre les deux approches
    """
    try:
        frequentist = calculate_z_test(
            control_conversions, control_trials,
            treatment_conversions, treatment_trials
        )
        
        bayesian = calculate_bayesian(
            control_conversions, control_trials,
            treatment_conversions, treatment_trials
        )
        
        return {
            "status": "success",
            "timestamp": datetime.utcnow().isoformat(),
            "comparison": {
                "frequentist": frequentist,
                "bayesian": bayesian
            }
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# LANCEMENT DE L'APPLICATION
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "api_fastapi:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Auto-reload en développement
        log_level="info"
    )
