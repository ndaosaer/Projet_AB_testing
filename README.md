# 🧪 Projet A/B Testing Professionnel

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Production--Ready-success.svg)]()

## 📋 Table des Matières

- [Vue d'ensemble](#vue-densemble)
- [Objectifs](#objectifs)
- [Structure du projet](#structure-du-projet)
- [Installation](#installation)
- [Utilisation](#utilisation)
- [Méthodologie](#méthodologie)
- [Résultats](#résultats)
- [Références](#références)

---

## 🎯 Vue d'ensemble

Ce projet implémente une **analyse A/B testing professionnelle et rigoureuse** pour comparer l'efficacité de deux versions de landing page :
- **Groupe Control** : Ancienne page (`old_page`)
- **Groupe Treatment** : Nouvelle page (`new_page`)

### Problématique Business
> *"Quelle version de notre landing page génère le meilleur taux de conversion ?"*

### Approche
Analyse statistique complète avec:
- Tests d'hypothèses (Z-test, Chi²)
- Calcul de puissance statistique
- Intervalles de confiance
- Visualisations professionnelles
- Recommandations actionnables

---

## 🎯 Objectifs

### Objectifs Techniques
✅ Implémenter une expérimentation contrôlée randomisée (RCT)  
✅ Calculer la taille d'échantillon nécessaire (power analysis)  
✅ Effectuer des tests statistiques rigoureux  
✅ Valider la qualité des données (SRM check)  
✅ Créer des visualisations professionnelles  

### Objectifs Business
💼 Déterminer quelle landing page maximise les conversions  
💼 Quantifier l'impact business (lift, ROI potentiel)  
💼 Fournir une recommandation data-driven claire  

---

## 📁 Structure du Projet

```
ab_testing_project/
│
├── notebooks/
│   └── AB_Testing_Analysis.ipynb       # Notebook interactif complet
│
├── scripts/
│   └── ab_testing_analysis.py          # Script Python réutilisable
│
├── data/
│   └── ab_data.csv                     # Dataset (local fallback)
│
├── reports/
│   ├── ab_test_report.txt              # Rapport texte détaillé
│   └── ab_test_results.csv             # Résultats au format CSV
│
├── visualizations/
│   ├── conversion_comparison.png       # Graphique des taux de conversion
│   └── funnel_analysis.png             # Entonnoir de conversion
│
├── requirements.txt                    # Dépendances Python
└── README.md                           # Documentation (ce fichier)
```

---

## 🔧 Installation

### Prérequis
- Python 3.8 ou supérieur
- pip (gestionnaire de paquets Python)
- Compte Kaggle (optionnel, pour importation automatique)

### Étape 1 : Cloner le repository
```bash
git clone https://github.com/votre-username/ab-testing-project.git
cd ab-testing-project
```

### Étape 2 : Créer un environnement virtuel (recommandé)
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows
```

### Étape 3 : Installer les dépendances
```bash
pip install -r requirements.txt
```

### Étape 4 : Configuration Kaggle (optionnel)
Pour télécharger automatiquement les données depuis Kaggle :

1. Créer un compte sur [Kaggle](https://www.kaggle.com/)
2. Obtenir votre API token : Account → API → Create New Token
3. Placer le fichier `kaggle.json` dans `~/.kaggle/`

```bash
mkdir -p ~/.kaggle
cp /path/to/kaggle.json ~/.kaggle/
chmod 600 ~/.kaggle/kaggle.json
```

---

## 🚀 Utilisation

### Option 1 : Script Python (Analyse automatisée)

```bash
cd scripts
python ab_testing_analysis.py
```

**Sortie :**
- Rapport texte : `reports/ab_test_report.txt`
- Résultats CSV : `reports/ab_test_results.csv`
- Graphiques : `visualizations/*.png`

### Option 2 : Notebook Jupyter (Exploration interactive)

```bash
jupyter notebook notebooks/AB_Testing_Analysis.ipynb
```

**Avantages :**
- Exécution cellule par cellule
- Exploration interactive des données
- Modification facile des paramètres (alpha, power, MDE)

### Option 3 : Utilisation de la classe `ABTestAnalyzer`

```python
from scripts.ab_testing_analysis import ABTestAnalyzer

# Initialisation
analyzer = ABTestAnalyzer(alpha=0.05, power=0.8)

# Chargement des données
analyzer.load_data_from_kaggle()  # Depuis Kaggle
# OU
analyzer.load_data('data/ab_data.csv')  # Depuis fichier local

# Contrôle qualité
analyzer.data_quality_check()

# Calcul de la taille d'échantillon
analyzer.calculate_sample_size(baseline_rate=0.12, mde=0.02)

# Analyse A/B Test
results = analyzer.perform_ab_test()

# Visualisations
analyzer.plot_conversion_rates(save_path='conversion.png')
analyzer.plot_funnel_analysis(save_path='funnel.png')

# Rapport
print(analyzer.generate_report())
```

---

## 📊 Méthodologie

### 1️⃣ Formulation des Hypothèses

**Hypothèse nulle (H₀)** : Il n'y a pas de différence entre les taux de conversion
```
H₀: p_treatment = p_control
```

**Hypothèse alternative (H₁)** : Les taux de conversion sont différents
```
H₁: p_treatment ≠ p_control
```

### 2️⃣ Calcul de la Taille d'Échantillon

Formule utilisée :
```
n = [(Z_α/2 * √(2p̄(1-p̄)) + Z_β * √(p₁(1-p₁) + p₂(1-p₂))) / (p₂ - p₁)]²
```

**Paramètres :**
- **α** (alpha) : 0.05 (risque de type I - faux positif)
- **β** (beta) : 0.20 (risque de type II - faux négatif)
- **Power (1-β)** : 0.80 (80% de chance de détecter un effet réel)
- **MDE** : Minimum Detectable Effect (à définir selon le contexte)

### 3️⃣ Tests Statistiques Employés

#### A. Z-Test pour Différence de Proportions
```python
z = (p̂_treatment - p̂_control) / SE_pooled
p_value = 2 * (1 - Φ(|z|))  # Test bilatéral
```

#### B. Test du Chi² d'Indépendance
```python
χ² = Σ [(Observé - Attendu)² / Attendu]
```

#### C. Intervalles de Confiance (95%)
```python
IC = (p̂₁ - p̂₂) ± 1.96 * SE_diff
```

### 4️⃣ Validation de Qualité

**Sample Ratio Mismatch (SRM)** : Vérifie l'équilibre de la randomisation
```python
χ²_SRM = Σ [(n_observed - n_expected)² / n_expected]
```

✅ **PASS** si p-value ≥ 0.05 (ratio 50/50 respecté)  
❌ **FAIL** si p-value < 0.05 (biais possible)

---

## 📈 Résultats Attendus

### Métriques Clés

| Métrique | Description |
|----------|-------------|
| **Taux de conversion** | % d'utilisateurs qui ont converti |
| **Différence absolue** | Écart en points de pourcentage |
| **Lift relatif** | Amélioration en % par rapport au control |
| **P-value** | Probabilité d'observer ces résultats si H₀ est vraie |
| **IC 95%** | Intervalle de confiance de la différence |

### Exemple de Sortie

```
📊 RÉSULTATS CLÉS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Taux de conversion Control   : 11.96%
Taux de conversion Treatment : 11.88%

Différence absolue : -0.08 points de pourcentage
Lift relatif       : -0.67%

Intervalle de confiance 95% : [-0.54%, 0.38%]

📐 TESTS STATISTIQUES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Z-statistic : -0.3412
P-value     : 0.7329

🎯 CONCLUSION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚪ PAS DE DIFFÉRENCE SIGNIFICATIVE
💡 Recommandation: Explorer d'autres optimisations
```

### Visualisations Générées

1. **Comparaison des taux de conversion** (avec IC 95%)
2. **Entonnoir de conversion** par groupe
3. **Distribution des conversions**

---

## 🧠 Interprétation des Résultats

### Décision Statistique

| P-value | α | Décision | Interprétation |
|---------|---|----------|----------------|
| < 0.05 | 0.05 | **Rejeter H₀** | Différence significative détectée |
| ≥ 0.05 | 0.05 | **Ne pas rejeter H₀** | Pas assez de preuves d'une différence |

### Recommandations Business

#### ✅ Si Treatment > Control (significatif)
```
DÉPLOYER la nouvelle page
→ Gain estimé : X% de conversions supplémentaires
→ Impact business : Positif et confirmé statistiquement
```

#### ❌ Si Treatment < Control (significatif)
```
CONSERVER l'ancienne page
→ La nouvelle version DIMINUE les conversions
→ Ne PAS déployer le traitement
```

#### ⚪ Si Non-significatif
```
POURSUIVRE les tests ou EXPLORER d'autres axes
→ Options :
  • Prolonger le test (augmenter n)
  • Tester d'autres variantes
  • Segmenter l'analyse (par device, source, etc.)
```

---

## 🔍 Analyses Avancées (Extensions Possibles)

### Segmentation
- Analyse par device (mobile vs desktop)
- Analyse par source de trafic
- Analyse par géographie
- Analyse temporelle (jour de la semaine, heure)

### Tests Multivariés
- Tester plusieurs éléments simultanément
- Analyse factorielle

### Méthodes Bayésiennes
- Probabilité que Treatment soit meilleur que Control
- Mise à jour continue des croyances

### Sequential Testing
- Arrêt précoce si résultats très clairs
- Early stopping rules

---

## 📚 Références

### Littérature Académique
1. **Kohavi, R., Tang, D., & Xu, Y. (2020).** *Trustworthy Online Controlled Experiments: A Practical Guide to A/B Testing.* Cambridge University Press.
2. **Deng, A., Xu, Y., Kohavi, R., & Walker, T. (2013).** *Improving the Sensitivity of Online Controlled Experiments by Utilizing Pre-Experiment Data.* WSDM.

### Outils en Ligne
- [Evan Miller's Sample Size Calculator](https://www.evanmiller.org/ab-testing/sample-size.html)
- [Optimizely Stats Engine](https://www.optimizely.com/optimization-glossary/ab-testing/)

### Datasets
- [Kaggle - A/B Testing Dataset](https://www.kaggle.com/datasets/zhangluyuan/ab-testing)

---

## 🤝 Contribution

Les contributions sont les bienvenues ! Pour contribuer :

1. Fork le projet
2. Créer une branche (`git checkout -b feature/amélioration`)
3. Commit vos changements (`git commit -m 'Ajout d'une fonctionnalité'`)
4. Push vers la branche (`git push origin feature/amélioration`)
5. Ouvrir une Pull Request

---

## 📄 Licence

Ce projet est sous licence MIT. Voir le fichier [LICENSE](LICENSE) pour plus de détails.

---

## ✉️ Contact

**Auteur** : Votre Nom  
**Email** : votre.email@example.com  
**LinkedIn** : [Votre Profil](https://linkedin.com/in/votre-profil)  
**GitHub** : [@votre-username](https://github.com/votre-username)

---

## 🙏 Remerciements

- Anthropic pour les ressources en analyse statistique
- Kaggle pour le dataset
- La communauté Data Science pour les bonnes pratiques

---

**⭐ Si ce projet vous a été utile, n'hésitez pas à lui donner une étoile !**
