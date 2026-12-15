# Projet de Cycle EPS – Sénégal

Ce plugin aide les **professeurs d'Éducation Physique et Sportive (EPS) du Sénégal** à rédiger le **Projet de Cycle** et les **Fiches pédagogiques** d'une classe, conformes aux textes officiels, puis à les exporter en **PDF et en Word** (A4 paysage, une séance par page, schémas d'organisation, filigrane au nom du professeur, logo de l'établissement).

Auteur : **Sékou Mané**, professeur d'EPS à Dakar – **BUWENTEN solutions**. Licence : CC BY 4.0.

## Fonctionnement en 4 étapes

1. **Collecte des informations** : établissement, IA, IEF, professeur, classe, effectif (garçons / filles), APSA, nombre et durée des séances, installations, matériel et niveau des élèves. Le plugin ne complète jamais une information manquante sans la confirmation du professeur.
2. **Projet de Cycle** (analyse de l'activité, caractéristiques des élèves, ressources et contraintes, objectifs, progression, grille d'évaluation sur 20, grille d'observation), présenté pour validation.
3. **Fiches de séance** selon la matrice officielle : 4 phases (prise en main, mise en train, corps de la séance, retour au calme) × 7 colonnes (intentions éducatives, objectifs opérationnels, situations, formations / évolutions, critères de réussite, dosage, consignes), présentées pour relecture.
4. **Export PDF + Word** avec page de garde, couleurs par phase, schémas et annexes (fiche d'évaluation, suivi du pouls, fiche d'enchaînement).

Le professeur peut écrire « direct » pour enchaîner les étapes sans validation intermédiaire.

## Références officielles intégrées

- Instructions Officielles de l'EPS au Sénégal
- Support pédagogique national PPG (Commission nationale EPS, novembre 2013)
- Code de Pointage Scolaire, 2e édition (gymnastique au sol, novembre 2013), avec le mini-enchaînement cumulatif obligatoire
- Barèmes nationaux 2014 des activités performatives (endurance, vitesse, demi-fond, sauts, lancers, natation, gain de force, BFEM et Baccalauréat)

## Exemple de demande

> Projet de cycle de handball pour la 4e B du CEM Exemple, IA de Dakar, IEF des Parcelles Assainies, 42 élèves (20 G / 22 F), 6 séances de 2 h, terrain de handball, 8 ballons, 30 coupelles, niveau débutant.

## Installation

Dans Claude, recherchez « Projet de Cycle EPS » dans les plugins. Dans Claude Code :

```
/plugin install projet-cycle-eps-senegal --marketplace sekoumane4-beep/projet-cycle-eps-senegal
```

## Ce que le plugin exécute (transparence)

- Le plugin contient **une seule compétence** (`skills/projet-cycle-eps-senegal/SKILL.md`) : des instructions pédagogiques et un script Python lisible, `generer_cycle.py`, écrit en clair dans ce fichier.
- À l'étape 4, Claude écrit ce script et un fichier de données JSON dans **son espace de travail**, installe si nécessaire les bibliothèques Python publiques `weasyprint`, `python-docx` et `matplotlib` avec `pip`, puis produit les fichiers PDF et Word.
- Le plugin **n'envoie aucune donnée vers un service extérieur**, n'appelle aucune API, ne contient ni serveur MCP ni hook, et ne modifie aucun réglage de Claude.
- Les seules données personnelles traitées sont celles que le professeur saisit lui-même (son nom, le nom de l'établissement, l'effectif de la classe). Les fiches d'évaluation sont produites vierges, et le professeur y inscrit lui-même les noms des élèves.

## Avertissement

Ce plugin est un outil d'aide à la préparation. Le professeur reste responsable du contenu de ses documents et de leur conformité aux directives de son inspection.
