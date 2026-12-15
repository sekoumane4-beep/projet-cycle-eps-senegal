# 🏃🏾 Projet de Cycle EPS – Sénégal (skill Claude)

Compétence (« skill ») pour **Claude** qui rédige automatiquement le **Projet de Cycle** et les **Fiches pédagogiques** d'une classe en EPS, conformes aux textes officiels du Sénégal, puis les exporte en **PDF et Word** (A4 paysage, une séance par page, schémas, filigrane au nom du professeur, logo de l'établissement).

> Auteur : **Sékou Mané** – professeur d'EPS, Dakar · **BUWENTEN solutions**
> Licence : [CC BY 4.0](LICENSE) – libre d'usage et de modification, en citant l'auteur.

---

## ✅ Ce que fait le skill

1. **Collecte** les informations de la classe (établissement, IA/IEF, effectif G/F, APSA, nombre et durée des séances, matériel, niveau…). Il **ne complète jamais** une donnée manquante sans votre confirmation.
2. **Présente le Projet de Cycle** (I. Analyse de l'activité → VII. Grille d'observation) et attend votre validation.
3. **Rédige les fiches** de séance (4 phases × 7 colonnes : intentions, objectifs opérationnels, situations, formations/évolutions, critères de réussite, dosage, consignes) et attend votre relecture.
4. **Exporte** le tout en **PDF + Word** avec page de garde, couleurs par phase, schémas et annexes.

Écrivez **« direct »** pour enchaîner sans les étapes de validation.

### Références intégrées
- Instructions Officielles de l'EPS (Sénégal)
- Support pédagogique national **PPG** (Commission nationale EPS, nov. 2013)
- **Code de Pointage Scolaire (CPS) 2e édition** – gymnastique au sol (nov. 2013), avec mini-enchaînement cumulatif obligatoire
- **Barèmes nationaux 2014** des activités performatives (athlétisme, natation, endurance, gain de force, BFEM / Bac)

---

## 📥 Installation dans Claude (site claude.ai ou application)

1. **Téléchargez** le fichier : [`dist/projet-cycle-eps-senegal.zip`](dist/projet-cycle-eps-senegal.zip) → bouton **« Download raw file »** (ne le décompressez pas).
2. Dans Claude, ouvrez **Customize › Skills** (Personnaliser › Compétences).
3. Cliquez sur **« + » › « Create skill » › « Upload a skill »** et choisissez le ZIP.
4. Vérifiez que le skill est **activé** et que **l'exécution de code** est activée dans les réglages (nécessaire pour produire le PDF et le Word).

### Utilisation
Ouvrez une nouvelle conversation et écrivez par exemple :

> « Projet de cycle de handball pour la 4e B du CEM …, IA de …, IEF de …, 42 élèves (20 G / 22 F), 6 séances de 2 h, terrain de hand, 8 ballons, 30 coupelles, niveau débutant. »

Claude vous demandera les informations manquantes, puis déroulera les 4 étapes. Envoyez le **logo** de l'établissement dans la conversation si vous le souhaitez.

## 💻 Installation dans Claude Code (développeurs)

```
/plugin marketplace add sekoumane4-beep/projet-cycle-eps-senegal
/plugin install projet-cycle-eps-senegal@buwenten-eps
```

---

## 📁 Contenu du dépôt
- `projet-cycle-eps-senegal/` : le plugin (manifeste, skill, README, licence)
- `dist/projet-cycle-eps-senegal.zip` : le skill prêt à importer dans Claude

## 🔄 Mises à jour
Les nouvelles versions sont publiées ici. Pour mettre à jour dans Claude : supprimez l'ancien skill dans **Customize › Skills**, puis importez le nouveau ZIP.

## 💬 Suggestions et corrections
Vous avez repéré une erreur (barème, élément du CPS…) ou souhaitez une nouvelle APSA ? Ouvrez une **Issue** sur cette page ou contactez l'auteur.

## ⚖️ Avertissement
Ce skill est un **outil d'aide à la préparation**. Le professeur reste responsable du contenu de ses documents et de leur conformité aux directives de son inspection.
