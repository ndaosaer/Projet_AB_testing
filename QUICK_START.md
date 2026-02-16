# 🚀 GUIDE DE DÉMARRAGE RAPIDE
## Projet A/B Testing Professionnel

---

## ⚡ Démarrage en 5 Minutes

### 1️⃣ Installation des Dépendances

```bash
# Créer un environnement virtuel (recommandé)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# OU
venv\Scripts\activate  # Windows

# Installer les packages
pip install -r requirements.txt
```

### 2️⃣ Configuration Kaggle (Optionnel - pour importation automatique)

```bash
# 1. Télécharger votre API key depuis Kaggle.com (Account → API → Create New Token)
# 2. Placer le fichier kaggle.json dans ~/.kaggle/
mkdir -p ~/.kaggle
mv ~/Downloads/kaggle.json ~/.kaggle/
chmod 600 ~/.kaggle/kaggle.json
```

### 3️⃣ Lancer l'Analyse

**Option A - Script automatisé (recommandé pour débutants) :**
```bash
cd scripts
python ab_testing_analysis.py
```

**Option B - Notebook interactif (recommandé pour exploration) :**
```bash
jupyter notebook notebooks/AB_Testing_Analysis.ipynb
```

---

## 📦 Contenu de l'Archive

```
ab_testing_project/
│
├── 📓 notebooks/
│   └── AB_Testing_Analysis.ipynb      ← Analyse interactive pas-à-pas
│
├── 🐍 scripts/
│   ├── ab_testing_analysis.py         ← Script principal automatisé
│   └── generate_pdf_report.py         ← Génération de rapport PDF
│
├── 📊 data/
│   └── (vide - les données seront téléchargées)
│
├── 📄 reports/
│   └── (les rapports y seront générés)
│
├── 📈 visualizations/
│   └── (les graphiques y seront sauvegardés)
│
├── 📋 requirements.txt                ← Liste des dépendances
└── 📖 README.md                       ← Documentation complète
```

---

## 🎯 Workflows Recommandés

### Workflow 1 : Analyse Rapide (15 min)
```bash
# 1. Installer
pip install -r requirements.txt

# 2. Lancer le script
cd scripts
python ab_testing_analysis.py

# 3. Consulter les résultats
# - Terminal : Résumé affiché
# - reports/ab_test_report.txt : Rapport détaillé
# - visualizations/*.png : Graphiques
```

### Workflow 2 : Exploration Approfondie (1-2h)
```bash
# 1. Ouvrir le notebook
jupyter notebook notebooks/AB_Testing_Analysis.ipynb

# 2. Exécuter cellule par cellule
# - Modifier les paramètres (alpha, MDE, etc.)
# - Expérimenter avec les visualisations
# - Ajouter des analyses personnalisées

# 3. Exporter vos résultats
# Le notebook permet de sauvegarder les résultats en CSV
```

### Workflow 3 : Utilisation Programmatique
```python
from scripts.ab_testing_analysis import ABTestAnalyzer

# Créer l'analyseur
analyzer = ABTestAnalyzer(alpha=0.05, power=0.8)

# Charger les données
analyzer.load_data_from_kaggle()  # Depuis Kaggle
# OU
analyzer.load_data('data/ab_data.csv')  # Fichier local

# Effectuer l'analyse
analyzer.data_quality_check()
analyzer.calculate_sample_size(baseline_rate=0.12, mde=0.02)
results = analyzer.perform_ab_test()

# Créer les visualisations
analyzer.plot_conversion_rates(save_path='results.png')

# Générer le rapport
print(analyzer.generate_report())
```

---

## 🔧 Paramètres Personnalisables

### Dans le Script Python :
```python
# Modifier les seuils statistiques
analyzer = ABTestAnalyzer(
    alpha=0.05,      # Seuil de significativité (5%)
    power=0.80       # Puissance statistique souhaitée (80%)
)

# Modifier les paramètres de taille d'échantillon
analyzer.calculate_sample_size(
    baseline_rate=0.12,   # Taux de conversion de base
    mde=0.02             # Effet minimal à détecter (2%)
)
```

### Dans le Notebook :
Vous pouvez facilement modifier les cellules pour :
- Changer les seuils alpha et beta
- Tester différents MDE
- Personnaliser les visualisations
- Ajouter des analyses de segmentation

---

## 📊 Sorties Générées

### 1. Rapport Texte (`reports/ab_test_report.txt`)
- Résumé exécutif
- Statistiques détaillées
- Tests d'hypothèses
- Recommandations

### 2. Résultats CSV (`reports/ab_test_results.csv`)
- Format tabulaire pour Excel/Google Sheets
- Facile à partager avec les stakeholders

### 3. Visualisations (`visualizations/*.png`)
- **conversion_comparison.png** : Comparaison des taux avec IC
- **funnel_analysis.png** : Entonnoir de conversion

### 4. Rapport PDF (`ab_testing_professional_report.pdf`)
- Document professionnel prêt à présenter
- Méthodologie complète
- Résultats et recommandations

---

## 🐛 Résolution de Problèmes

### Problème : "Module not found"
**Solution :**
```bash
pip install --upgrade -r requirements.txt
```

### Problème : Kaggle API ne fonctionne pas
**Solution 1 :** Vérifier que `kaggle.json` est dans `~/.kaggle/`
```bash
ls -la ~/.kaggle/kaggle.json
chmod 600 ~/.kaggle/kaggle.json
```

**Solution 2 :** Utiliser un fichier local
```python
# Dans le script, modifier :
analyzer.load_data('data/ab_data.csv')
# Au lieu de :
analyzer.load_data_from_kaggle()
```

### Problème : Jupyter ne démarre pas
**Solution :**
```bash
pip install --upgrade jupyter notebook
jupyter notebook --generate-config
```

---

## 💡 Conseils pour les Débutants

### 1. Commencez par le Notebook
Le notebook `AB_Testing_Analysis.ipynb` est **conçu pour l'apprentissage** :
- Explications détaillées à chaque étape
- Exécution cellule par cellule
- Visualisations immédiates

### 2. Lisez le README complet
Le fichier `README.md` contient :
- Contexte théorique sur l'A/B testing
- Formules statistiques utilisées
- Références académiques
- Exemples d'interprétation

### 3. Modifiez les Paramètres
N'hésitez pas à expérimenter :
```python
# Essayez différents seuils
alpha = 0.01  # Plus strict (1%)
alpha = 0.10  # Moins strict (10%)

# Testez différents MDE
mde = 0.01   # 1% d'amélioration (plus petit effet)
mde = 0.05   # 5% d'amélioration (plus grand effet)
```

---

## 📚 Prochaines Étapes

### Pour Aller Plus Loin :

1. **Analyse de Segmentation**
   - Comparer les résultats par device (mobile vs desktop)
   - Analyser par source de trafic
   - Segmenter par géographie

2. **Tests Multivariés**
   - Tester plusieurs éléments simultanément
   - Analyse factorielle

3. **Approches Bayésiennes**
   - Calculer P(Treatment > Control)
   - Mise à jour continue des croyances

4. **Sequential Testing**
   - Arrêt précoce du test si résultats clairs
   - Early stopping rules

### Ressources Recommandées :

📖 **Livres :**
- *Trustworthy Online Controlled Experiments* - Kohavi et al.
- *Statistical Methods in Online A/B Testing*

🔗 **Outils en ligne :**
- [Evan Miller's Sample Size Calculator](https://www.evanmiller.org/ab-testing/sample-size.html)
- [Optimizely Stats Engine](https://www.optimizely.com/stats-engine/)

🎓 **Cours :**
- Coursera : A/B Testing by Google
- Udacity : A/B Testing for Business Analysts

---

## ✉️ Support

**Questions ou problèmes ?**
- Consultez le README.md pour la documentation complète
- Vérifiez les exemples dans le notebook
- Lisez les commentaires dans `ab_testing_analysis.py`

---

## 🎉 Félicitations !

Vous êtes maintenant prêt à lancer votre première analyse A/B testing professionnelle !

**Bon courage et bonne analyse ! 📊🚀**
