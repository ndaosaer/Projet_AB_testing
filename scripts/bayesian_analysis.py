"""
Analyses Bayésiennes Avancées pour A/B Testing
================================================
Implémentation professionnelle des méthodes bayésiennes pour A/B testing
"""

import numpy as np
from scipy import stats
from scipy.special import beta as beta_function
import matplotlib.pyplot as plt
import seaborn as sns


class BayesianABTest:
    """
    Analyseur A/B Test avec approche Bayésienne
    
    Avantages par rapport à l'approche fréquentiste :
    - Probabilité directe que Treatment > Control
    - Mise à jour continue des croyances
    - Interprétation plus intuitive
    - Intégration du prior knowledge
    """
    
    def __init__(self, alpha_prior=1, beta_prior=1):
        """
        Initialisation avec priors Beta(α, β)
        
        Parameters:
        -----------
        alpha_prior : float
            Paramètre α du prior Beta (défaut: 1 = prior uniforme)
        beta_prior : float
            Paramètre β du prior Beta (défaut: 1 = prior uniforme)
        """
        self.alpha_prior = alpha_prior
        self.beta_prior = beta_prior
        self.results = {}
        
    def update_posterior(self, conversions, trials):
        """
        Met à jour la distribution postérieure
        
        Posterior Beta(α + conversions, β + non-conversions)
        
        Parameters:
        -----------
        conversions : int
            Nombre de conversions observées
        trials : int
            Nombre total d'essais
        
        Returns:
        --------
        tuple : (alpha_posterior, beta_posterior)
        """
        alpha_post = self.alpha_prior + conversions
        beta_post = self.beta_prior + (trials - conversions)
        return alpha_post, beta_post
    
    def analyze(self, control_conv, control_trials, treatment_conv, treatment_trials):
        """
        Analyse bayésienne complète
        
        Parameters:
        -----------
        control_conv : int
            Conversions dans le groupe control
        control_trials : int
            Taille du groupe control
        treatment_conv : int
            Conversions dans le groupe treatment
        treatment_trials : int
            Taille du groupe treatment
        """
        print("\n" + "="*70)
        print("ANALYSE BAYÉSIENNE A/B TEST")
        print("="*70)
        
        # Posteriors
        alpha_c, beta_c = self.update_posterior(control_conv, control_trials)
        alpha_t, beta_t = self.update_posterior(treatment_conv, treatment_trials)
        
        print(f"\n DISTRIBUTIONS POSTÉRIEURES")
        print("-" * 70)
        print(f"Control   : Beta(α={alpha_c:.0f}, β={beta_c:.0f})")
        print(f"Treatment : Beta(α={alpha_t:.0f}, β={beta_t:.0f})")
        
        # Moyennes postérieures (espérance)
        mean_control = alpha_c / (alpha_c + beta_c)
        mean_treatment = alpha_t / (alpha_t + beta_t)
        
        print(f"\n ESTIMATIONS POSTÉRIEURES")
        print("-" * 70)
        print(f"E[θ_control]   = {mean_control:.4f} ({mean_control*100:.2f}%)")
        print(f"E[θ_treatment] = {mean_treatment:.4f} ({mean_treatment*100:.2f}%)")
        
        # Intervalles de crédibilité à 95%
        ci_control = stats.beta.interval(0.95, alpha_c, beta_c)
        ci_treatment = stats.beta.interval(0.95, alpha_t, beta_t)
        
        print(f"\n INTERVALLES DE CRÉDIBILITÉ 95%")
        print("-" * 70)
        print(f"Control   : [{ci_control[0]*100:.2f}%, {ci_control[1]*100:.2f}%]")
        print(f"Treatment : [{ci_treatment[0]*100:.2f}%, {ci_treatment[1]*100:.2f}%]")
        
        # Probabilité que Treatment > Control (Monte Carlo)
        prob_treatment_better = self.probability_treatment_better(
            alpha_c, beta_c, alpha_t, beta_t, n_samples=100000
        )
        
        print(f"\n PROBABILITÉ BAYÉSIENNE")
        print("-" * 70)
        print(f"P(θ_treatment > θ_control) = {prob_treatment_better:.4f} ({prob_treatment_better*100:.2f}%)")
        
        # Expected Loss (perte attendue si on choisit mal)
        expected_loss_treatment, expected_loss_control = self.expected_loss(
            alpha_c, beta_c, alpha_t, beta_t
        )
        
        print(f"\n PERTE ATTENDUE (Expected Loss)")
        print("-" * 70)
        print(f"Si on choisit Treatment : {expected_loss_treatment:.6f} ({expected_loss_treatment*100:.4f}%)")
        print(f"Si on choisit Control   : {expected_loss_control:.6f} ({expected_loss_control*100:.4f}%)")
        
        # Lift relatif
        relative_lift = (mean_treatment - mean_control) / mean_control
        print(f"\n LIFT RELATIF")
        print("-" * 70)
        print(f"Lift attendu : {relative_lift*100:.2f}%")
        
        # Intervalle de crédibilité pour le lift
        lift_credible_interval = self.lift_credible_interval(
            alpha_c, beta_c, alpha_t, beta_t
        )
        print(f"IC 95% du lift : [{lift_credible_interval[0]*100:.2f}%, {lift_credible_interval[1]*100:.2f}%]")
        
        # Décision
        print(f"\n DÉCISION BAYÉSIENNE")
        print("=" * 70)
        
        if prob_treatment_better > 0.95:
            decision = "DÉPLOYER TREATMENT"
            explanation = f"Très forte probabilité ({prob_treatment_better*100:.1f}%) que Treatment soit meilleur"
        elif prob_treatment_better > 0.90:
            decision = "DÉPLOYER TREATMENT (avec prudence)"
            explanation = f"Forte probabilité ({prob_treatment_better*100:.1f}%) que Treatment soit meilleur"
        elif prob_treatment_better < 0.05:
            decision = "CONSERVER CONTROL"
            explanation = f"Très forte probabilité ({(1-prob_treatment_better)*100:.1f}%) que Control soit meilleur"
        elif prob_treatment_better < 0.10:
            decision = "CONSERVER CONTROL"
            explanation = f"Forte probabilité ({(1-prob_treatment_better)*100:.1f}%) que Control soit meilleur"
        else:
            decision = "INCONCLUSIVE - POURSUIVRE LE TEST"
            explanation = f"Probabilités trop équilibrées ({prob_treatment_better*100:.1f}% vs {(1-prob_treatment_better)*100:.1f}%)"
        
        print(f"{decision}")
        print(f" {explanation}")
        
        # Stockage des résultats
        self.results = {
            'control': {
                'alpha_posterior': alpha_c,
                'beta_posterior': beta_c,
                'mean': mean_control,
                'credible_interval': ci_control
            },
            'treatment': {
                'alpha_posterior': alpha_t,
                'beta_posterior': beta_t,
                'mean': mean_treatment,
                'credible_interval': ci_treatment
            },
            'prob_treatment_better': prob_treatment_better,
            'expected_loss_treatment': expected_loss_treatment,
            'expected_loss_control': expected_loss_control,
            'relative_lift': relative_lift,
            'lift_credible_interval': lift_credible_interval,
            'decision': decision
        }
        
        return self.results
    
    def probability_treatment_better(self, alpha_c, beta_c, alpha_t, beta_t, n_samples=100000):
        """
        Calcule P(θ_treatment > θ_control) via Monte Carlo
        
        Returns:
        --------
        float : Probabilité que treatment soit meilleur
        """
        # Échantillonnage des posteriors
        theta_control = np.random.beta(alpha_c, beta_c, n_samples)
        theta_treatment = np.random.beta(alpha_t, beta_t, n_samples)
        
        # Proportion où treatment > control
        prob = np.mean(theta_treatment > theta_control)
        return prob
    
    def expected_loss(self, alpha_c, beta_c, alpha_t, beta_t, n_samples=100000):
        """
        Calcule la perte attendue pour chaque décision
        
        Expected Loss = E[max(0, θ_autre - θ_choisi)]
        
        Returns:
        --------
        tuple : (loss si on choisit treatment, loss si on choisit control)
        """
        # Échantillonnage
        theta_control = np.random.beta(alpha_c, beta_c, n_samples)
        theta_treatment = np.random.beta(alpha_t, beta_t, n_samples)
        
        # Perte si on choisit treatment mais control est meilleur
        loss_treatment = np.mean(np.maximum(0, theta_control - theta_treatment))
        
        # Perte si on choisit control mais treatment est meilleur
        loss_control = np.mean(np.maximum(0, theta_treatment - theta_control))
        
        return loss_treatment, loss_control
    
    def lift_credible_interval(self, alpha_c, beta_c, alpha_t, beta_t, 
                               credibility=0.95, n_samples=100000):
        """
        Calcule l'intervalle de crédibilité du lift relatif
        
        Returns:
        --------
        tuple : (lower_bound, upper_bound) du lift
        """
        # Échantillonnage
        theta_control = np.random.beta(alpha_c, beta_c, n_samples)
        theta_treatment = np.random.beta(alpha_t, beta_t, n_samples)
        
        # Calcul du lift pour chaque échantillon
        lift = (theta_treatment - theta_control) / theta_control
        
        # Percentiles pour l'intervalle de crédibilité
        lower = (1 - credibility) / 2
        upper = 1 - lower
        
        ci = np.percentile(lift, [lower * 100, upper * 100])
        return tuple(ci)
    
    def plot_posteriors(self, save_path=None):
        """
        Visualise les distributions postérieures
        """
        if not self.results:
            raise ValueError("Aucun résultat disponible. Exécutez analyze() d'abord.")
        
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        
        # Paramètres
        alpha_c = self.results['control']['alpha_posterior']
        beta_c = self.results['control']['beta_posterior']
        alpha_t = self.results['treatment']['alpha_posterior']
        beta_t = self.results['treatment']['beta_posterior']
        
        # 1. Distributions postérieures
        x = np.linspace(0, 1, 1000)
        y_control = stats.beta.pdf(x, alpha_c, beta_c)
        y_treatment = stats.beta.pdf(x, alpha_t, beta_t)
        
        axes[0, 0].plot(x, y_control, 'r-', linewidth=2, label='Control', alpha=0.7)
        axes[0, 0].plot(x, y_treatment, 'b-', linewidth=2, label='Treatment', alpha=0.7)
        axes[0, 0].fill_between(x, y_control, alpha=0.3, color='red')
        axes[0, 0].fill_between(x, y_treatment, alpha=0.3, color='blue')
        axes[0, 0].axvline(self.results['control']['mean'], color='red', 
                          linestyle='--', label=f"E[θ_c]={self.results['control']['mean']:.4f}")
        axes[0, 0].axvline(self.results['treatment']['mean'], color='blue', 
                          linestyle='--', label=f"E[θ_t]={self.results['treatment']['mean']:.4f}")
        axes[0, 0].set_xlabel('Taux de conversion', fontsize=12, fontweight='bold')
        axes[0, 0].set_ylabel('Densité de probabilité', fontsize=12, fontweight='bold')
        axes[0, 0].set_title('Distributions Postérieures Beta', fontsize=14, fontweight='bold')
        axes[0, 0].legend(fontsize=10)
        axes[0, 0].grid(alpha=0.3)
        
        # 2. Distribution du lift
        n_samples = 50000
        theta_c_samples = np.random.beta(alpha_c, beta_c, n_samples)
        theta_t_samples = np.random.beta(alpha_t, beta_t, n_samples)
        lift_samples = (theta_t_samples - theta_c_samples) / theta_c_samples
        
        axes[0, 1].hist(lift_samples, bins=100, alpha=0.7, color='green', edgecolor='black')
        axes[0, 1].axvline(0, color='red', linestyle='--', linewidth=2, label='Aucun effet')
        axes[0, 1].axvline(np.mean(lift_samples), color='blue', linestyle='-', 
                          linewidth=2, label=f'Lift moyen: {np.mean(lift_samples)*100:.2f}%')
        
        # Intervalle de crédibilité
        ci = self.results['lift_credible_interval']
        axes[0, 1].axvline(ci[0], color='orange', linestyle=':', linewidth=2)
        axes[0, 1].axvline(ci[1], color='orange', linestyle=':', linewidth=2, 
                          label=f'IC 95%: [{ci[0]*100:.2f}%, {ci[1]*100:.2f}%]')
        
        axes[0, 1].set_xlabel('Lift Relatif', fontsize=12, fontweight='bold')
        axes[0, 1].set_ylabel('Fréquence', fontsize=12, fontweight='bold')
        axes[0, 1].set_title('Distribution du Lift Relatif', fontsize=14, fontweight='bold')
        axes[0, 1].legend(fontsize=9)
        axes[0, 1].grid(alpha=0.3)
        
        # 3. Probabilité cumulée
        prob_better = self.results['prob_treatment_better']
        
        categories = ['Treatment\nMeilleur', 'Control\nMeilleur']
        probabilities = [prob_better, 1 - prob_better]
        colors_bar = ['#2ECC71' if prob_better > 0.5 else '#E74C3C', 
                      '#E74C3C' if prob_better > 0.5 else '#2ECC71']
        
        bars = axes[1, 0].bar(categories, probabilities, color=colors_bar, 
                             alpha=0.7, edgecolor='black', linewidth=2)
        axes[1, 0].set_ylabel('Probabilité', fontsize=12, fontweight='bold')
        axes[1, 0].set_title('P(Treatment > Control)', fontsize=14, fontweight='bold')
        axes[1, 0].set_ylim([0, 1])
        axes[1, 0].axhline(0.5, color='gray', linestyle='--', alpha=0.5)
        axes[1, 0].grid(axis='y', alpha=0.3)
        
        # Annotations
        for bar, prob in zip(bars, probabilities):
            height = bar.get_height()
            axes[1, 0].text(bar.get_x() + bar.get_width()/2., height + 0.02,
                           f'{prob*100:.1f}%',
                           ha='center', va='bottom', fontweight='bold', fontsize=12)
        
        # 4. Expected Loss
        loss_t = self.results['expected_loss_treatment']
        loss_c = self.results['expected_loss_control']
        
        categories_loss = ['Choisir\nTreatment', 'Choisir\nControl']
        losses = [loss_t * 100, loss_c * 100]  # En %
        colors_loss = ['#2ECC71' if loss_t < loss_c else '#E74C3C',
                       '#E74C3C' if loss_t < loss_c else '#2ECC71']
        
        bars_loss = axes[1, 1].bar(categories_loss, losses, color=colors_loss,
                                   alpha=0.7, edgecolor='black', linewidth=2)
        axes[1, 1].set_ylabel('Perte Attendue (%)', fontsize=12, fontweight='bold')
        axes[1, 1].set_title('Expected Loss (Minimiser)', fontsize=14, fontweight='bold')
        axes[1, 1].grid(axis='y', alpha=0.3)
        
        # Annotations
        for bar, loss in zip(bars_loss, losses):
            height = bar.get_height()
            axes[1, 1].text(bar.get_x() + bar.get_width()/2., height + 0.001,
                           f'{loss:.4f}%',
                           ha='center', va='bottom', fontweight='bold', fontsize=11)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"\n Graphique bayésien sauvegardé: {save_path}")
        
        return fig
    
    def value_of_information(self, alpha_c, beta_c, alpha_t, beta_t, 
                            cost_per_sample=1.0, n_samples=10000):
        """
        Calcule la valeur de l'information (VOI)
        = Combien vaut-il la peine de collecter plus de données ?
        
        Returns:
        --------
        float : Valeur attendue de l'information parfaite
        """
        # Expected loss actuel (avant information supplémentaire)
        current_loss = min(
            self.results['expected_loss_treatment'],
            self.results['expected_loss_control']
        )
        
        # VOI = current_loss (car avec info parfaite, loss = 0)
        voi = current_loss
        
        return voi


def main():
    """
    Exemple d'utilisation de l'analyse bayésienne
    """
    print("ANALYSE BAYÉSIENNE AVANCÉE - DÉMONSTRATION")
    print("=" * 70)
    
    # Données exemple (à remplacer par vraies données)
    control_conversions = 17489
    control_trials = 145274
    treatment_conversions = 17264
    treatment_trials = 145311
    
    # Créer l'analyseur avec prior uniforme
    bayesian = BayesianABTest(alpha_prior=1, beta_prior=1)
    
    # Effectuer l'analyse
    results = bayesian.analyze(
        control_conversions, control_trials,
        treatment_conversions, treatment_trials
    )
    
    # Créer les visualisations
    bayesian.plot_posteriors(save_path='../visualizations/bayesian_analysis.png')
    
    print("\n" + "=" * 70)
    print("ANALYSE BAYÉSIENNE TERMINÉE")
    print("=" * 70)
    
    return results


if __name__ == "__main__":
    main()
