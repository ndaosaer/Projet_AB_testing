# 📄 RAPPORT LATEX - GUIDE DE COMPILATION

## Structure des Fichiers

```
latex/
├── rapport_principal.tex      ← Fichier maître (Chapitres 1-2)
├── chapitre3_methodologie.tex ← Chapitre 3
├── references.bib             ← Bibliographie BibTeX
├── images/                    ← Dossier pour les images
│   ├── logo_universite.png
│   └── ...
└── README_LATEX.md            ← Ce fichier
```

## Prérequis

### Installation LaTeX

#### Linux (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install texlive-full
sudo apt-get install texlive-lang-french
sudo apt-get install biber
```

#### macOS
```bash
brew install --cask mactex
```

#### Windows
Télécharger et installer [MiKTeX](https://miktex.org/download) ou [TeX Live](https://www.tug.org/texlive/)

### Vérification
```bash
pdflatex --version
biber --version
```

## Compilation

### Méthode 1 : Compilation Complète (Recommandée)

```bash
cd latex/

# Première passe LaTeX
pdflatex rapport_principal.tex

# Compilation bibliographie
biber rapport_principal

# Deuxième passe LaTeX (références croisées)
pdflatex rapport_principal.tex

# Troisième passe LaTeX (finalisation)
pdflatex rapport_principal.tex
```

### Méthode 2 : Script Automatisé

```bash
#!/bin/bash
# compile_rapport.sh

pdflatex -interaction=nonstopmode rapport_principal.tex
biber rapport_principal
pdflatex -interaction=nonstopmode rapport_principal.tex
pdflatex -interaction=nonstopmode rapport_principal.tex

# Nettoyage fichiers temporaires
rm *.aux *.log *.out *.toc *.lof *.lot *.bbl *.blg *.bcf *.run.xml

echo "✅ Compilation terminée: rapport_principal.pdf"
```

Utilisation :
```bash
chmod +x compile_rapport.sh
./compile_rapport.sh
```

### Méthode 3 : Avec latexmk (Automatique)

```bash
latexmk -pdf -pdflatex="pdflatex -interaction=nonstopmode" rapport_principal.tex

# Nettoyage
latexmk -c
```

### Méthode 4 : Overleaf (En Ligne)

1. Créer un compte sur [Overleaf](https://www.overleaf.com)
2. Nouveau Projet → Upload Project
3. Compresser le dossier `latex/` en ZIP
4. Uploader et compiler

## Structure du Document

### Chapitres Inclus dans rapport_principal.tex

1. **Page de garde** : Titre, auteur, institution
2. **Résumé** : Abstract en français
3. **Remerciements**
4. **Table des matières** : Générée automatiquement
5. **Liste des abréviations**
6. **Chapitre 1** : Introduction générale
7. **Chapitre 2** : Fondements théoriques

### Chapitres dans fichiers séparés

- `chapitre3_methodologie.tex` : Méthodologie et données
- `chapitre4_architecture.tex` : Architecture logicielle (à créer)
- `chapitre5_resultats.tex` : Résultats (à créer)
- `chapitre6_discussion.tex` : Discussion (à créer)
- `chapitre7_conclusion.tex` : Conclusion (à créer)
- `annexes.tex` : Annexes techniques (à créer)

## Inclusion de Chapitres Supplémentaires

Pour ajouter les chapitres manquants au document principal, ajouter dans `rapport_principal.tex` :

```latex
% Après le chapitre 2
\input{chapitre3_methodologie}
\input{chapitre4_architecture}
\input{chapitre5_resultats}
\input{chapitre6_discussion}
\input{chapitre7_conclusion}

% Avant \end{document}
\appendix
\input{annexes}
```

## Personnalisation

### Logo de l'Université

Remplacer `logo_universite.png` dans le dossier `images/` par votre logo.

### Informations Personnelles

Dans `rapport_principal.tex`, modifier :

```latex
\author{
    \textbf{Votre Nom}\\          % ← Changer ici
    \textit{Département...}\\
    Université XYZ\\               % ← Changer ici
}
```

### Couleurs du Thème

Dans le préambule :

```latex
\definecolor{primaryblue}{RGB}{25,118,210}    % Bleu principal
\definecolor{secondaryblue}{RGB}{66,165,245}  % Bleu secondaire
\definecolor{accentorange}{RGB}{255,152,0}    % Accent orange
```

## Packages Requis

Les packages suivants doivent être installés (inclus dans texlive-full) :

**Essentiels :**
- babel (français)
- inputenc, fontenc
- biblatex
- hyperref

**Mathématiques :**
- amsmath, amssymb, amsthm
- mathtools, physics

**Graphiques :**
- graphicx, tikz
- pgfplots

**Tableaux :**
- booktabs, longtable, multirow

**Code source :**
- listings, minted

## Résolution de Problèmes

### Erreur : "File not found"

**Solution :** Vérifier les chemins des fichiers `\input{}` et `\includegraphics{}`

### Erreur : "Undefined control sequence"

**Solution :** Vérifier que tous les packages nécessaires sont installés

### Bibliographie non générée

**Solution :** 
1. Vérifier que `references.bib` est dans le même dossier
2. Exécuter `biber` (pas `bibtex`)
3. Recompiler avec `pdflatex`

### Caractères accentués mal affichés

**Solution :** S'assurer que l'encodage est UTF-8

```latex
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
```

### Images non trouvées

**Solution :** Créer le dossier `images/` et y placer les fichiers

```bash
mkdir -p images/
cp /chemin/vers/logo.png images/logo_universite.png
```

## Génération de Graphiques TikZ

Pour les graphiques complexes, utiliser :

```latex
\begin{tikzpicture}
\begin{axis}[
    xlabel={X},
    ylabel={Y},
    grid=major
]
\addplot[blue, mark=*] coordinates {
    (0,0) (1,1) (2,4) (3,9)
};
\end{axis}
\end{tikzpicture}
```

## Export en Différents Formats

### PDF (par défaut)
```bash
pdflatex rapport_principal.tex
```

### HTML (via tex4ht)
```bash
htlatex rapport_principal.tex
```

### DOCX (via Pandoc)
```bash
pandoc rapport_principal.tex -o rapport_principal.docx
```

## Optimisation de la Compilation

Pour accélérer la compilation :

```bash
# Mode draft (pas d'images)
pdflatex -draftmode rapport_principal.tex

# Compilation parallèle
latexmk -pdf -pvc rapport_principal.tex
```

## Contrôle de Version

Pour versionner avec Git :

```bash
# .gitignore
*.aux
*.log
*.out
*.toc
*.lof
*.lot
*.bbl
*.blg
*.bcf
*.run.xml
*.fls
*.fdb_latexmk
*.synctex.gz
```

## Outils Recommandés

### Éditeurs LaTeX

1. **TeXstudio** (gratuit, multiplateforme)
   - Autocomplétion
   - Vérification orthographique
   - Prévisualisation PDF intégrée

2. **Overleaf** (en ligne)
   - Collaboration en temps réel
   - Aucune installation requise
   - Historique des versions

3. **VS Code** + extension LaTeX Workshop
   - Intégration Git
   - Snippets personnalisables
   - Build automatique

### Gestion Bibliographique

- **JabRef** : Gestionnaire de références BibTeX
- **Zotero** + Better BibTeX : Export automatique
- **Mendeley** : Intégration cloud

## Checklist Avant Soumission

- [ ] Compiler 3 fois pour références croisées correctes
- [ ] Vérifier toutes les figures sont présentes
- [ ] Vérifier table des matières complète
- [ ] Vérifier bibliographie complète
- [ ] Vérifier numérotation des pages
- [ ] Vérifier orthographe et grammaire
- [ ] Tester ouverture du PDF sur différents lecteurs
- [ ] Vérifier taille du fichier (< 50 MB généralement)

## Support et Aide

**Documentation officielle LaTeX :**
- https://www.latex-project.org/help/documentation/

**Forums :**
- https://tex.stackexchange.com/

**Tutoriels :**
- https://www.overleaf.com/learn

**Contact :**
- Email : votre.email@universite.edu

---

**Bonne compilation ! 📝✨**
