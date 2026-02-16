"""
A/B Testing Analysis - Professional Implementation
===================================================
Analyse statistique complète pour comparer deux versions de landing page
Auteur: Projet A/B Testing 
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from scipy.stats import chi2_contingency, norm, proportions_ztest
import warnings
warnings.filterwarnings('ignore')

# Configuration visuelle
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 10

class ABTestAnalyzer:
    """
    Classe pour gérer l'analyse complète d'un test A/B
    """
    
    def __init__(self, data_path=None, alpha=0.05, power=0.8):
        """
        Initialisation de l'analyseur A/B
        
        Parameters:
        -----------
        data_path : str
            Chemin vers le fichier de données
        alpha : float
            Seuil de significativité (défaut: 0.05)
        power : float
            Puissance statistique souhaitée (défaut: 0.8)
        """
        self.data_path = data_path
        self.alpha = alpha
        self.power = power
        self.df = None
        self.results = {}
        
    def load_data_from_kaggle(self, dataset_name="zhangluyuan/ab-testing"):
        """
        Charge les données directement depuis Kaggle
        
        Parameters:
        -----------
        dataset_name : str
            Nom du dataset Kaggle
        """
        try:
            import kagglehub
            print(" Téléchargement du dataset depuis Kaggle...")
            path = kagglehub.dataset_download(dataset_name)
            print(f" Dataset téléchargé dans: {path}")
            
            # Recherche du fichier CSV
            import os
            csv_files = [f for f in os.listdir(path) if f.endswith('.csv')]
            if csv_files:
                self.data_path = os.path.join(path, csv_files[0])
                print(f" Fichier trouvé: {csv_files[0]}")
                return True
            else:
                print(" Aucun fichier CSV trouvé")
                return False
                
        except Exception as e:
            print(f" Erreur lors du téléchargement depuis Kaggle: {e}")
            print(" Utilisation du fichier local...")
            return False
    
    def load_data(self, local_path=None):
        """
        Charge les données depuis un fichier local
        
        Parameters:
        -----------
        local_path : str
            Chemin vers le fichier local (optionnel)
        """
        if local_path:
            self.data_path = local_path
            
        if self.data_path is None:
            raise ValueError("Aucun chemin de données spécifié")
            
        print(f" Chargement des données depuis: {self.data_path}")
        self.df = pd.read_csv(self.data_path)
        print(f" Données chargées: {len(self.df)} observations")
        return self.df
    
    def data_quality_check(self):
        """
        Vérifie la qualité et l'intégrité des données
        """
        print("\n" + "="*70)
        print(" CONTRÔLE QUALITÉ DES DONNÉES")
        print("="*70)
        
        # Informations générales
        print(f"\n Dimensions: {self.df.shape[0]} lignes × {self.df.shape[1]} colonnes")
        print(f"\n Colonnes: {list(self.df.columns)}")
        
        # Valeurs manquantes
        missing = self.df.isnull().sum()
        if missing.sum() > 0:
            print(f"\n  Valeurs manquantes:\n{missing[missing > 0]}")
        else:
            print("\n Aucune valeur manquante")
        
        # Doublons
        duplicates = self.df.duplicated().sum()
        print(f"\n Doublons: {duplicates}")
        
        # Distribution des groupes
        print(f"\n Distribution des groupes:")
        group_dist = self.df['group'].value_counts()
        print(group_dist)
        print(f"\nProportions: {group_dist / len(self.df)}")
        
        # Sample Ratio Mismatch (SRM) Check
        self.check_sample_ratio_mismatch()
        
        # Statistiques de conversion
        print(f"\n Taux de conversion par groupe:")
        conversion_by_group = self.df.groupby('group')['converted'].agg(['mean', 'sum', 'count'])
        conversion_by_group['conversion_rate_%'] = conversion_by_group['mean'] * 100
        print(conversion_by_group)
        
        return conversion_by_group
    
    def check_sample_ratio_mismatch(self):
        """
        Vérifie si la randomisation est correcte (test SRM)
        Un déséquilibre significatif indique un problème de randomisation
        """
        print(f"\n TEST SRM (Sample Ratio Mismatch)")
        print("-" * 50)
        
        observed = self.df['group'].value_counts().sort_index()
        total = len(self.df)
        expected_ratio = 0.5  # On attend 50/50
        
        expected = np.array([total * expected_ratio, total * expected_ratio])
        
        # Chi-square test
        chi2_stat = np.sum((observed.values - expected) ** 2 / expected)
        p_value = 1 - stats.chi2.cdf(chi2_stat, df=1)
        
        print(f"Observations: Control={observed.iloc[0]}, Treatment={observed.iloc[1]}")
        print(f"Attendu (50/50): {expected[0]:.0f} par groupe")
        print(f"Chi-square statistic: {chi2_stat:.4f}")
        print(f"P-value: {p_value:.4f}")
        
        if p_value < 0.05:
            print("  ALERTE: Déséquilibre significatif détecté (p < 0.05)")
            print("   La randomisation pourrait être biaisée!")
        else:
            print(" Ratio équilibré - Randomisation correcte")
        
        self.results['srm_test'] = {
            'chi2_stat': chi2_stat,
            'p_value': p_value,
            'balanced': p_value >= 0.05
        }
    
    def calculate_sample_size(self, baseline_rate, mde, alpha=None, power=None):
        """
        Calcule la taille d'échantillon nécessaire
        
        Parameters:
        -----------
        baseline_rate : float
            Taux de conversion de référence (control)
        mde : float
            Minimum Detectable Effect (différence minimale à détecter)
        alpha : float
            Seuil de significativité
        power : float
            Puissance statistique
        """
        if alpha is None:
            alpha = self.alpha
        if power is None:
            power = self.power
            
        print(f"\n CALCUL DE LA TAILLE D'ÉCHANTILLON")
        print("-" * 50)
        
        # Formule de Evan Miller pour proportions
        p1 = baseline_rate
        p2 = baseline_rate + mde
        
        z_alpha = norm.ppf(1 - alpha/2)
        z_beta = norm.ppf(power)
        
        p_avg = (p1 + p2) / 2
        
        n = ((z_alpha * np.sqrt(2 * p_avg * (1 - p_avg)) + 
              z_beta * np.sqrt(p1 * (1-p1) + p2 * (1-p2))) / (p2 - p1)) ** 2
        
        n = int(np.ceil(n))
        
        print(f"Baseline rate: {p1*100:.2f}%")
        print(f"Target rate: {p2*100:.2f}%")
        print(f"MDE (effet minimal): {mde*100:.2f}%")
        print(f"Alpha (risque type I): {alpha}")
        print(f"Power (1 - β): {power}")
        print(f"\n Taille minimale par groupe: {n:,} utilisateurs")
        print(f"   Total pour les 2 groupes: {n*2:,} utilisateurs")
        
        self.results['sample_size'] = {
            'n_per_group': n,
            'total': n*2,
            'baseline_rate': baseline_rate,
            'mde': mde
        }
        
        return n
    
    def perform_ab_test(self):
        """
        Réalise le test A/B complet avec plusieurs méthodes statistiques
        """
        print("\n" + "="*70)
        print(" ANALYSE STATISTIQUE A/B TEST")
        print("="*70)
        
        # Extraction des données par groupe
        control = self.df[self.df['group'] == 'control']['converted']
        treatment = self.df[self.df['group'] == 'treatment']['converted']
        
        n_control = len(control)
        n_treatment = len(treatment)
        conv_control = control.sum()
        conv_treatment = treatment.sum()
        rate_control = control.mean()
        rate_treatment = treatment.mean()
        
        print(f"\n MÉTRIQUES PAR GROUPE")
        print("-" * 50)
        print(f"Control   : {conv_control}/{n_control} = {rate_control*100:.2f}%")
        print(f"Treatment : {conv_treatment}/{n_treatment} = {rate_treatment*100:.2f}%")
        print(f"Différence absolue: {(rate_treatment - rate_control)*100:.2f} pp")
        print(f"Lift relatif: {((rate_treatment/rate_control - 1)*100):.2f}%")
        
        # 1. Z-TEST POUR PROPORTIONS (méthode principale)
        print(f"\n 1. Z-TEST (Two-Proportion Z-Test)")
        print("-" * 50)
        
        # Calcul manuel du z-test
        p_pool = (conv_control + conv_treatment) / (n_control + n_treatment)
        se_pool = np.sqrt(p_pool * (1 - p_pool) * (1/n_control + 1/n_treatment))
        z_stat = (rate_treatment - rate_control) / se_pool
        p_value_z = 2 * (1 - norm.cdf(abs(z_stat)))
        
        # Intervalle de confiance pour la différence
        se_diff = np.sqrt(rate_control*(1-rate_control)/n_control + 
                          rate_treatment*(1-rate_treatment)/n_treatment)
        ci_low = (rate_treatment - rate_control) - 1.96 * se_diff
        ci_high = (rate_treatment - rate_control) + 1.96 * se_diff
        
        print(f"Z-statistic: {z_stat:.4f}")
        print(f"P-value: {p_value_z:.4f}")
        print(f"IC 95% de la différence: [{ci_low*100:.2f}%, {ci_high*100:.2f}%]")
        
        # 2. CHI-SQUARE TEST
        print(f"\n 2. CHI-SQUARE TEST")
        print("-" * 50)
        
        contingency_table = pd.crosstab(self.df['group'], self.df['converted'])
        chi2, p_value_chi2, dof, expected = chi2_contingency(contingency_table)
        
        print(f"Chi-square statistic: {chi2:.4f}")
        print(f"P-value: {p_value_chi2:.4f}")
        print(f"Degrees of freedom: {dof}")
        
        # 3. CALCUL DE LA PUISSANCE STATISTIQUE
        print(f"\n 3. PUISSANCE STATISTIQUE POST-HOC")
        print("-" * 50)
        
        effect_size = abs(rate_treatment - rate_control)
        pooled_std = np.sqrt(p_pool * (1 - p_pool))
        cohen_h = 2 * np.arcsin(np.sqrt(rate_treatment)) - 2 * np.arcsin(np.sqrt(rate_control))
        
        # Estimation de la puissance
        z_alpha = norm.ppf(1 - self.alpha/2)
        z_beta = (abs(z_stat) - z_alpha)
        power_observed = norm.cdf(z_beta)
        
        print(f"Effect size (différence): {effect_size*100:.2f}%")
        print(f"Cohen's h: {cohen_h:.4f}")
        print(f"Puissance estimée: {power_observed:.2%}")
        
        # 4. DÉCISION STATISTIQUE
        print(f"\n 4. CONCLUSION STATISTIQUE")
        print("-" * 50)
        
        significant = p_value_z < self.alpha
        
        if significant:
            if rate_treatment > rate_control:
                decision = " TRAITEMENT GAGNANT"
                recommendation = "La nouvelle page performe significativement mieux"
            else:
                decision = " TRAITEMENT PERDANT"
                recommendation = "L'ancienne page performe significativement mieux"
        else:
            decision = " PAS DE DIFFÉRENCE SIGNIFICATIVE"
            recommendation = "Pas assez de preuves pour conclure à une différence"
        
        print(f"Seuil alpha: {self.alpha}")
        print(f"P-value: {p_value_z:.4f}")
        print(f"\n{decision}")
        print(f" Recommandation: {recommendation}")
        
        # Stockage des résultats
        self.results['ab_test'] = {
            'control_rate': rate_control,
            'treatment_rate': rate_treatment,
            'absolute_diff': rate_treatment - rate_control,
            'relative_lift': (rate_treatment/rate_control - 1),
            'z_statistic': z_stat,
            'p_value': p_value_z,
            'ci_95': (ci_low, ci_high),
            'chi2_statistic': chi2,
            'p_value_chi2': p_value_chi2,
            'effect_size': effect_size,
            'power': power_observed,
            'significant': significant,
            'decision': decision
        }
        
        return self.results['ab_test']
    
    def plot_conversion_rates(self, save_path=None):
        """
        Visualise les taux de conversion avec intervalles de confiance
        """
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        
        # Graphique 1: Taux de conversion avec IC
        groups = ['Control\n(old_page)', 'Treatment\n(new_page)']
        rates = [self.results['ab_test']['control_rate'] * 100,
                self.results['ab_test']['treatment_rate'] * 100]
        
        # Calcul des IC pour chaque groupe
        control_data = self.df[self.df['group'] == 'control']['converted']
        treatment_data = self.df[self.df['group'] == 'treatment']['converted']
        
        ci_control = 1.96 * np.sqrt(rates[0]/100 * (1-rates[0]/100) / len(control_data)) * 100
        ci_treatment = 1.96 * np.sqrt(rates[1]/100 * (1-rates[1]/100) / len(treatment_data)) * 100
        
        errors = [ci_control, ci_treatment]
        
        colors = ['#FF6B6B', '#4ECDC4']
        bars = axes[0].bar(groups, rates, color=colors, alpha=0.7, edgecolor='black', linewidth=1.5)
        axes[0].errorbar(groups, rates, yerr=errors, fmt='none', ecolor='black', 
                        capsize=10, capthick=2, linewidth=2)
        
        # Annotations
        for i, (bar, rate) in enumerate(zip(bars, rates)):
            height = bar.get_height()
            axes[0].text(bar.get_x() + bar.get_width()/2., height + errors[i] + 0.1,
                        f'{rate:.2f}%',
                        ha='center', va='bottom', fontweight='bold', fontsize=12)
        
        axes[0].set_ylabel('Taux de conversion (%)', fontsize=12, fontweight='bold')
        axes[0].set_title('Comparaison des taux de conversion\n(avec IC 95%)', 
                         fontsize=13, fontweight='bold')
        axes[0].grid(axis='y', alpha=0.3)
        axes[0].set_ylim(0, max(rates) * 1.3)
        
        # Graphique 2: Différence et intervalle de confiance
        diff = (rates[1] - rates[0])
        ci_diff = (self.results['ab_test']['ci_95'][1] - self.results['ab_test']['ci_95'][0]) / 2 * 100
        
        axes[1].barh(['Différence'], [diff], color='#95E1D3', alpha=0.7, 
                    edgecolor='black', linewidth=1.5)
        axes[1].errorbar([diff], ['Différence'], xerr=ci_diff, fmt='none', 
                        ecolor='black', capsize=10, capthick=2, linewidth=2)
        
        # Ligne de référence à 0
        axes[1].axvline(x=0, color='red', linestyle='--', linewidth=2, label='Aucune différence')
        
        axes[1].text(diff, 0, f'{diff:.2f} pp', 
                    ha='left' if diff > 0 else 'right', va='center',
                    fontweight='bold', fontsize=12, 
                    bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
        
        axes[1].set_xlabel('Différence (points de pourcentage)', fontsize=12, fontweight='bold')
        axes[1].set_title('Différence de conversion\n(Treatment - Control)', 
                         fontsize=13, fontweight='bold')
        axes[1].grid(axis='x', alpha=0.3)
        axes[1].legend()
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f" Graphique sauvegardé: {save_path}")
        
        return fig
    
    def plot_funnel_analysis(self, save_path=None):
        """
        Analyse en entonnoir de conversion
        """
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # Données
        control_visitors = len(self.df[self.df['group'] == 'control'])
        control_converted = self.df[self.df['group'] == 'control']['converted'].sum()
        
        treatment_visitors = len(self.df[self.df['group'] == 'treatment'])
        treatment_converted = self.df[self.df['group'] == 'treatment']['converted'].sum()
        
        stages = ['Visiteurs', 'Conversions']
        control_values = [control_visitors, control_converted]
        treatment_values = [treatment_visitors, treatment_converted]
        
        x = np.arange(len(stages))
        width = 0.35
        
        bars1 = ax.bar(x - width/2, control_values, width, label='Control', 
                      color='#FF6B6B', alpha=0.7, edgecolor='black')
        bars2 = ax.bar(x + width/2, treatment_values, width, label='Treatment', 
                      color='#4ECDC4', alpha=0.7, edgecolor='black')
        
        # Annotations
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{int(height):,}',
                       ha='center', va='bottom', fontweight='bold')
        
        ax.set_ylabel('Nombre d\'utilisateurs', fontsize=12, fontweight='bold')
        ax.set_title('Entonnoir de conversion par groupe', fontsize=13, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(stages, fontsize=11)
        ax.legend(fontsize=11)
        ax.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f" Graphique sauvegardé: {save_path}")
        
        return fig
    
    def generate_report(self):
        """
        Génère un rapport complet des résultats
        """
        report = f"""
{'='*80}
                        RAPPORT D'ANALYSE A/B TEST
{'='*80}

 RÉSUMÉ EXÉCUTIF
{'-'*80}
Hypothèse testée: La nouvelle landing page augmente les conversions
Période d'analyse: {self.df['timestamp'].min()} à {self.df['timestamp'].max()}
Taille de l'échantillon: {len(self.df):,} utilisateurs

 RÉPARTITION DES GROUPES
{'-'*80}
Control (old_page)   : {len(self.df[self.df['group']=='control']):,} utilisateurs
Treatment (new_page) : {len(self.df[self.df['group']=='treatment']):,} utilisateurs

 RÉSULTATS CLÉS
{'-'*80}
Taux de conversion Control   : {self.results['ab_test']['control_rate']*100:.2f}%
Taux de conversion Treatment : {self.results['ab_test']['treatment_rate']*100:.2f}%

Différence absolue : {self.results['ab_test']['absolute_diff']*100:.2f} points de pourcentage
Lift relatif       : {self.results['ab_test']['relative_lift']*100:.2f}%

Intervalle de confiance 95% : [{self.results['ab_test']['ci_95'][0]*100:.2f}%, {self.results['ab_test']['ci_95'][1]*100:.2f}%]

 TESTS STATISTIQUES
{'-'*80}
Z-statistic : {self.results['ab_test']['z_statistic']:.4f}
P-value     : {self.results['ab_test']['p_value']:.4f}
Seuil alpha : {self.alpha}

Chi² statistic : {self.results['ab_test']['chi2_statistic']:.4f}
P-value Chi²   : {self.results['ab_test']['p_value_chi2']:.4f}

Puissance statistique : {self.results['ab_test']['power']:.2%}

 CONCLUSION
{'-'*80}
{self.results['ab_test']['decision']}

Significativité statistique : {'OUI' if self.results['ab_test']['significant'] else 'NON'}
(p-value {'<' if self.results['ab_test']['significant'] else '>='} {self.alpha})

 VALIDATIONS QUALITÉ
{'-'*80}
Sample Ratio Mismatch : {'PASS' if self.results['srm_test']['balanced'] else 'FAIL'}
P-value SRM : {self.results['srm_test']['p_value']:.4f}

 RECOMMANDATIONS
{'-'*80}
"""
        if self.results['ab_test']['significant']:
            if self.results['ab_test']['treatment_rate'] > self.results['ab_test']['control_rate']:
                report += """
 DÉPLOYER la nouvelle page (treatment) en production
   - Gain estimé en conversion: {:.2f}%
   - Impact business positif confirmé statistiquement
""".format(self.results['ab_test']['relative_lift']*100)
            else:
                report += """
 CONSERVER l'ancienne page (control)
   - La nouvelle page diminue les conversions
   - Ne pas déployer le traitement
"""
        else:
            report += """
 POURSUIVRE les tests ou explorer d'autres optimisations
   - Pas de différence statistiquement significative détectée
   - Options: Augmenter la taille d'échantillon, tester d'autres variantes
"""
        
        report += f"\n{'='*80}\n"
        
        return report


def main():
    """
    Fonction principale pour exécuter l'analyse A/B
    """
    print(" DÉMARRAGE DE L'ANALYSE A/B TESTING")
    print("="*70)
    
    # Initialisation de l'analyseur
    analyzer = ABTestAnalyzer(alpha=0.05, power=0.8)
    
    # Tentative de chargement depuis Kaggle
    kaggle_success = analyzer.load_data_from_kaggle()
    
    # Fallback vers fichier local si échec Kaggle
    if not kaggle_success:
        local_path = "data/ab_data.csv"  # À adapter selon votre structure
        try:
            analyzer.load_data(local_path)
        except:
            print(" Impossible de charger les données")
            print(" Assurez-vous d'avoir installé kagglehub ou de fournir un chemin local")
            return
    
    # 1. Contrôle qualité des données
    analyzer.data_quality_check()
    
    # 2. Calcul de la taille d'échantillon (théorique)
    baseline = 0.12  # Estimation du taux de conversion de base
    mde = 0.02       # On veut détecter une différence de 2%
    analyzer.calculate_sample_size(baseline_rate=baseline, mde=mde)
    
    # 3. Analyse A/B Test
    results = analyzer.perform_ab_test()
    
    # 4. Visualisations
    print("\n Génération des visualisations...")
    analyzer.plot_conversion_rates(save_path="../visualizations/conversion_comparison.png")
    analyzer.plot_funnel_analysis(save_path="../visualizations/funnel_analysis.png")
    
    # 5. Génération du rapport
    print("\n Génération du rapport...")
    report = analyzer.generate_report()
    print(report)
    
    # Sauvegarde du rapport
    with open('../reports/ab_test_report.txt', 'w', encoding='utf-8') as f:
        f.write(report)
    print(" Rapport sauvegardé: reports/ab_test_report.txt")
    
    print("\n" + "="*70)
    print(" ANALYSE TERMINÉE AVEC SUCCÈS")
    print("="*70)


if __name__ == "__main__":
    main()
