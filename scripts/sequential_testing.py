"""
Sequential Testing avec Alpha Spending Functions
=================================================
Permet d'arrêter le test A/B plus tôt si les résultats sont clairs
tout en contrôlant le taux d'erreur de type I (false positive rate)
"""

import numpy as np
from scipy import stats
from scipy.special import betainc
import matplotlib.pyplot as plt
import seaborn as sns


class SequentialABTest:
    """
    Test A/B Séquentiel avec contrôle du Family-Wise Error Rate (FWER)
    
    Méthodes implémentées:
    - O'Brien-Fleming boundary (conservateur)
    - Pocock boundary (libéral)
    - Alpha spending function (Lan-DeMets)
    """
    
    def __init__(self, alpha=0.05, max_n=None, n_looks=10, 
                 spending_function='obf'):
        """
        Initialisation du test séquentiel
        
        Parameters:
        -----------
        alpha : float
            Niveau de significativité global (défaut: 0.05)
        max_n : int
            Taille maximale de l'échantillon par groupe
        n_looks : int
            Nombre de regards intermédiaires prévus
        spending_function : str
            'obf' (O'Brien-Fleming), 'pocock', ou 'kim-demets'
        """
        self.alpha = alpha
        self.max_n = max_n
        self.n_looks = n_looks
        self.spending_function = spending_function
        self.looks_performed = []
        self.boundaries = []
        
    def obrien_fleming_boundary(self, information_fraction):
        """
        Calcule la boundary O'Brien-Fleming
        
        Plus conservateur au début, devient libéral vers la fin
        
        Parameters:
        -----------
        information_fraction : float
            Fraction de l'information totale (entre 0 et 1)
        
        Returns:
        --------
        float : Z-score boundary
        """
        if information_fraction <= 0:
            return np.inf
        
        # Formule O'Brien-Fleming
        z_alpha = stats.norm.ppf(1 - self.alpha / 2)
        boundary = z_alpha / np.sqrt(information_fraction)
        
        return boundary
    
    def pocock_boundary(self, information_fraction):
        """
        Calcule la boundary Pocock (constante)
        
        Plus libéral au début, permet arrêt plus précoce
        
        Returns:
        --------
        float : Z-score boundary (constant)
        """
        # Approximation de la constante de Pocock
        # Pour alpha=0.05 et many looks, c ≈ 2.178
        c = 2.178  # À affiner selon n_looks
        return c
    
    def alpha_spending_obf(self, information_fraction):
        """
        Alpha spending function style O'Brien-Fleming (Lan-DeMets)
        
        Parameters:
        -----------
        information_fraction : float
            t = n_current / n_max (entre 0 et 1)
        
        Returns:
        --------
        float : Alpha dépensé cumulativement jusqu'à t
        """
        if information_fraction <= 0:
            return 0
        if information_fraction >= 1:
            return self.alpha
        
        # Formule Lan-DeMets O'Brien-Fleming
        z_alpha = stats.norm.ppf(1 - self.alpha / 2)
        alpha_spent = 2 * (1 - stats.norm.cdf(z_alpha / np.sqrt(information_fraction)))
        
        return alpha_spent
    
    def calculate_boundary(self, n_current, n_max):
        """
        Calcule la boundary critique pour un regard donné
        
        Parameters:
        -----------
        n_current : int
            Taille actuelle de l'échantillon
        n_max : int
            Taille maximale prévue
        
        Returns:
        --------
        float : Z-score critique
        """
        information_fraction = n_current / n_max
        
        if self.spending_function == 'obf':
            boundary = self.obrien_fleming_boundary(information_fraction)
        elif self.spending_function == 'pocock':
            boundary = self.pocock_boundary(information_fraction)
        else:  # kim-demets or other
            # Utiliser alpha spending
            alpha_spent = self.alpha_spending_obf(information_fraction)
            
            # Si ce n'est pas le premier look, soustraire l'alpha déjà dépensé
            if len(self.boundaries) > 0:
                alpha_increment = alpha_spent - sum([b['alpha_spent'] for b in self.boundaries])
            else:
                alpha_increment = alpha_spent
            
            # Convertir en Z-score
            boundary = stats.norm.ppf(1 - alpha_increment / 2)
        
        return boundary
    
    def perform_look(self, control_conv, control_n, treatment_conv, treatment_n):
        """
        Effectue un regard intermédiaire sur les données
        
        Parameters:
        -----------
        control_conv : int
            Conversions dans control
        control_n : int
            Taille de control
        treatment_conv : int
            Conversions dans treatment
        treatment_n : int
            Taille de treatment
        
        Returns:
        --------
        dict : Résultats du regard (continue, stop, boundary, z_stat, etc.)
        """
        print(f"\n{'='*70}")
        print(f" REGARD INTERMÉDIAIRE #{len(self.looks_performed) + 1}")
        print(f"{'='*70}")
        
        # Taux de conversion
        p_control = control_conv / control_n
        p_treatment = treatment_conv / treatment_n
        
        print(f"\n DONNÉES ACTUELLES:")
        print(f"-" * 70)
        print(f"Control   : {control_conv}/{control_n} = {p_control*100:.2f}%")
        print(f"Treatment : {treatment_conv}/{treatment_n} = {p_treatment*100:.2f}%")
        print(f"Différence: {(p_treatment - p_control)*100:.2f} pp")
        
        # Z-statistic
        p_pooled = (control_conv + treatment_conv) / (control_n + treatment_n)
        se_pooled = np.sqrt(p_pooled * (1 - p_pooled) * (1/control_n + 1/treatment_n))
        
        if se_pooled == 0:
            z_stat = 0
        else:
            z_stat = (p_treatment - p_control) / se_pooled
        
        # Calculer la boundary
        n_current = min(control_n, treatment_n)
        if self.max_n is None:
            self.max_n = n_current * 2  # Estimation
        
        boundary = self.calculate_boundary(n_current, self.max_n)
        
        # Information fraction
        info_frac = n_current / self.max_n
        
        print(f"\n STATISTIQUES:")
        print(f"-" * 70)
        print(f"Information fraction: {info_frac*100:.1f}% ({n_current}/{self.max_n})")
        print(f"Z-statistic: {z_stat:.4f}")
        print(f"Boundary (critique): ±{boundary:.4f}")
        print(f"Fonction: {self.spending_function.upper()}")
        
        # Décision
        if abs(z_stat) >= boundary:
            decision = "STOP"
            if z_stat > 0:
                winner = "TREATMENT"
                color = "Green"
            else:
                winner = "CONTROL"
                color = "Red"
            
            print(f"\n{color} DÉCISION: ARRÊTER LE TEST")
            print(f" {winner} est significativement meilleur")
            print(f"   |Z| = {abs(z_stat):.4f} > {boundary:.4f}")
            
            should_continue = False
        else:
            decision = "CONTINUE"
            winner = None
            
            print(f"\n DÉCISION: POURSUIVRE LE TEST")
            print(f" Pas encore de différence significative")
            print(f"   |Z| = {abs(z_stat):.4f} < {boundary:.4f}")
            
            should_continue = True
        
        # Alpha dépensé
        if self.spending_function != 'pocock':
            alpha_spent = self.alpha_spending_obf(info_frac)
        else:
            alpha_spent = None
        
        # Stockage du regard
        look_result = {
            'look_number': len(self.looks_performed) + 1,
            'n_current': n_current,
            'info_fraction': info_frac,
            'control_rate': p_control,
            'treatment_rate': p_treatment,
            'z_statistic': z_stat,
            'boundary': boundary,
            'alpha_spent': alpha_spent,
            'decision': decision,
            'winner': winner,
            'should_continue': should_continue
        }
        
        self.looks_performed.append(look_result)
        
        return look_result
    
    def plot_sequential_boundaries(self, save_path=None):
        """
        Visualise les boundaries et le chemin du Z-statistic
        """
        if not self.looks_performed:
            raise ValueError("Aucun regard effectué. Appelez perform_look() d'abord.")
        
        fig, axes = plt.subplots(2, 1, figsize=(14, 10))
        
        # 1. Z-statistic path avec boundaries
        info_fracs = [look['info_fraction'] for look in self.looks_performed]
        z_stats = [look['z_statistic'] for look in self.looks_performed]
        boundaries_upper = [look['boundary'] for look in self.looks_performed]
        boundaries_lower = [-look['boundary'] for look in self.looks_performed]
        
        # Tracer les boundaries théoriques
        info_range = np.linspace(0.01, 1, 100)
        theoretical_boundaries = [self.calculate_boundary(int(f * self.max_n), self.max_n) 
                                 for f in info_range]
        
        axes[0].plot(info_range, theoretical_boundaries, 'r--', 
                    linewidth=2, alpha=0.7, label='Upper Boundary')
        axes[0].plot(info_range, [-b for b in theoretical_boundaries], 'r--', 
                    linewidth=2, alpha=0.7, label='Lower Boundary')
        
        # Zone de continuation
        axes[0].fill_between(info_range, theoretical_boundaries, 
                            [-b for b in theoretical_boundaries],
                            alpha=0.2, color='gray', label='Zone de continuation')
        
        # Path du Z-statistic
        axes[0].plot(info_fracs, z_stats, 'bo-', linewidth=2, 
                    markersize=8, label='Z-statistic observé')
        
        # Ligne de référence
        axes[0].axhline(0, color='black', linestyle='-', alpha=0.3)
        
        # Annotations
        for i, (frac, z) in enumerate(zip(info_fracs, z_stats)):
            axes[0].annotate(f'Look {i+1}', xy=(frac, z), 
                           xytext=(10, 10), textcoords='offset points',
                           fontsize=9, bbox=dict(boxstyle='round', 
                           facecolor='wheat', alpha=0.7))
        
        axes[0].set_xlabel('Information Fraction', fontsize=12, fontweight='bold')
        axes[0].set_ylabel('Z-statistic', fontsize=12, fontweight='bold')
        axes[0].set_title(f'Sequential Boundaries ({self.spending_function.upper()})', 
                         fontsize=14, fontweight='bold')
        axes[0].legend(fontsize=10)
        axes[0].grid(alpha=0.3)
        axes[0].set_xlim([0, 1])
        
        # 2. Alpha spending over time
        if self.spending_function != 'pocock':
            alpha_cumulative = [look['alpha_spent'] if look['alpha_spent'] 
                              else 0 for look in self.looks_performed]
            
            axes[1].plot(info_fracs, alpha_cumulative, 'go-', 
                        linewidth=2, markersize=8, label='Alpha dépensé (cumulatif)')
            axes[1].axhline(self.alpha, color='red', linestyle='--', 
                          linewidth=2, label=f'Alpha total = {self.alpha}')
            
            # Alpha théorique
            theoretical_alpha = [self.alpha_spending_obf(f) for f in info_range]
            axes[1].plot(info_range, theoretical_alpha, 'b--', 
                        alpha=0.5, label='Alpha spending function')
            
            axes[1].set_xlabel('Information Fraction', fontsize=12, fontweight='bold')
            axes[1].set_ylabel('Alpha Cumulatif', fontsize=12, fontweight='bold')
            axes[1].set_title('Alpha Spending Over Time', fontsize=14, fontweight='bold')
            axes[1].legend(fontsize=10)
            axes[1].grid(alpha=0.3)
            axes[1].set_xlim([0, 1])
            axes[1].set_ylim([0, self.alpha * 1.2])
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"\n Graphique sequential sauvegardé: {save_path}")
        
        return fig
    
    def summary_report(self):
        """
        Génère un rapport résumé du test séquentiel
        """
        print(f"\n{'='*70}")
        print("RAPPORT SÉQUENTIEL")
        print(f"{'='*70}")
        
        print(f"\nParamètres:")
        print(f"  - Alpha global: {self.alpha}")
        print(f"  - Fonction: {self.spending_function.upper()}")
        print(f"  - Nombre de regards: {len(self.looks_performed)}")
        
        print(f"\nHistorique des regards:")
        print(f"-" * 70)
        
        for look in self.looks_performed:
            print(f"\nLook {look['look_number']}:")
            print(f"  • Info fraction: {look['info_fraction']*100:.1f}%")
            print(f"  • Z-stat: {look['z_statistic']:.4f}")
            print(f"  • Boundary: ±{look['boundary']:.4f}")
            print(f"  • Décision: {look['decision']}")
            if look['winner']:
                print(f"  • Gagnant: {look['winner']}")
        
        # Résultat final
        last_look = self.looks_performed[-1]
        
        print(f"\n{'='*70}")
        print("RÉSULTAT FINAL")
        print(f"{'='*70}")
        
        if last_look['decision'] == 'STOP':
            print(f" Test arrêté à {last_look['info_fraction']*100:.1f}% de l'échantillon")
            print(f" Gagnant: {last_look['winner']}")
            
            # Calcul de l'économie
            samples_saved = self.max_n * 2 * (1 - last_look['info_fraction'])
            print(f" Échantillons économisés: {int(samples_saved):,}")
        else:
            print(f" Test doit continuer")
            print(f" Progression: {last_look['info_fraction']*100:.1f}%")


def main():
    """
    Exemple d'utilisation du Sequential Testing
    """
    print(" SEQUENTIAL TESTING - DÉMONSTRATION")
    print("=" * 70)
    
    # Initialiser le test séquentiel
    sequential = SequentialABTest(
        alpha=0.05,
        max_n=150000,  # Taille max par groupe
        n_looks=5,
        spending_function='obf'  # O'Brien-Fleming
    )
    
    # Simuler plusieurs regards à différentes étapes
    looks_schedule = [
        (3500, 30000, 3400, 30000),   # 20% de l'échantillon
        (7000, 60000, 6900, 60000),   # 40%
        (10500, 90000, 10300, 90000), # 60%
        (14000, 120000, 13600, 120000), # 80%
        (17489, 145274, 17264, 145311)  # Données complètes
    ]
    
    for i, (cc, cn, tc, tn) in enumerate(looks_schedule):
        result = sequential.perform_look(cc, cn, tc, tn)
        
        if not result['should_continue']:
            print(f"\n Test arrêté au regard #{i+1}")
            break
    
    # Générer le rapport
    sequential.summary_report()
    
    # Visualisations
    sequential.plot_sequential_boundaries(
        save_path='../visualizations/sequential_boundaries.png'
    )
    
    print("\n" + "=" * 70)
    print("SEQUENTIAL TESTING TERMINÉ")
    print("=" * 70)


if __name__ == "__main__":
    main()
