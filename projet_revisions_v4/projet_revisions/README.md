# Projet « Révise, tu l’as mérité » : site de révisions avec récompenses

Un site (un seul fichier HTML) pour réviser 4 matières. Plus le score global monte, plus les surprises se débloquent.
Site publié (version de départ) : https://claude.ai/artifact/VviPWaKfBabkJbadopSsyj
Prénom configuré : Sauryanne.

## 1. Contenu du dossier

| Dossier | Contenu |
|---|---|
| `site/revisions.html` | **Le site complet** (HTML + CSS + JavaScript + images intégrées). Il fonctionne en l’ouvrant directement dans un navigateur, sans serveur. |
| `data/quiz_export.json` | Export lisible de **tous les quiz** : 25 quiz, 268 questions, options, bonne réponse, explication, image associée. Pratique pour reprendre les questions dans un autre outil. |
| `images/` | Les images intégrées dans le site, extraites en fichiers : `cours_ihm/` (schémas des diapos), `figures_stats/` (figures des annales de stats), `schemas_svg/` (MinMax, Dijkstra, diagonale A*, ln(x+1) dessinés à la main en SVG). |
| `sources/` | Les PDF d’origine (annales, TD, cours, TP), classés par matière. |
| `tools/test_site.py` | Petit test automatique avec Playwright (ouvre le site, fait un quiz, lance un examen blanc, détecte les erreurs JavaScript). |

## 2. Les 4 matières et les quiz

| Matière (id) | Quiz (id) | Source dans `sources/` |
|---|---|---|
| Statistiques (`stat`) | Entraînement (`stat`) | extraits des 5 examens |
| | Annale 2020 régression (`a2020r`), Annale 2020 ANOVA (`a2020a`) | `Examen_..._janvier2020` |
| | Annale 2021 (`a2021`) | `..._janvier2021` |
| | Annale 2022 (`a2022`) | `..._janvier2022` |
| | Annale 2023 (`a2023`) | `..._decembre2023` |
| | Annale 2024 (`a2024`) | `..._decembre2024` |
| Systèmes dynamiques (`sd`) | Entraînement TD (`sd1`) | `ENSC_SD_TD1_V07`, `SD_TD02_V10` |
| | Annale 2021 (`sd2`) | `partiel_SD_2021_corrigé` |
| | Annale 2022 (`sd3`) | `annale_2022` |
| | Annale 2023 (`sd4`) | `annales_2023` |
| | Annale 2024 (`sd5`) | `annale_2024` |
| | Partiel 2025 (`sd6`) | `ENSC_SD_épreuve_2025_corrigée` |
| | DM 2023 (`sd7`), DM 2024 (`sd8`) | `ENSC_SD_DM_2023_corrigé`, `DM_2024_corrigé` |
| IHM / facteurs humains (`ihm`) | `ihm1` à `ihm5` | `Resume_examen_FH_ingenierie_cognitive.pdf` |
| Bases de l’IA (`ia`) | `ia1` Dijkstra/A*, `ia2` modélisation et contraintes, `ia3` jeux et robotique, `ia4` algorithmes génétiques, `ia5` TP reconnaissance des formes | `Exercices_IA`, `exercicess_IA`, `inge2_IA_TP_algo_gene_moon_landing`, `TP_reconnaissance_des_formes` |

## 3. Règles du jeu (comportement du site)

- **Score global** = (somme des meilleurs scores de chaque quiz) / (nombre total de questions de toutes les matières). Un quiz jamais fait compte 0. Le score ne baisse jamais : on garde le meilleur résultat de chaque quiz.
- **Récompenses** (dans `CONFIG.rewards`, champ `need` en %) :
  - 75 % : 🎟️ la sortie. Message : « Dis à ton amoureux si tu veux une surprise pour le nouvel an ou si tu veux planifier avec lui. »
  - 90 % : 🎁 la vraie surprise. Message : « La VRAIE surprise : envoie une capture de ce message à ton chéri et tu auras ton cadeau (s’il est prêt). »
- **Les quiz** : questions dans un ordre aléatoire à chaque tentative, réponses mélangées, correction après chaque réponse, refaire autant que voulu.
- **🔁 Revoir mes erreurs** : un quiz composé des questions ratées (stocké en local). Une question réussie sort de la liste.
- **⏱ Examen blanc** (un par matière) : 20 questions au hasard, 1,5 minute par question, chrono. Il ne compte pas dans le score global.
- **Mode aperçu** : ajouter `#apercu` à la fin de l’adresse ouvre toutes les récompenses pour voir leur rendu, sans toucher aux vrais scores.
- **Sauvegarde** : `localStorage` du navigateur, clé `revisions-v2`. Pour tout remettre à zéro : vider les données du site ou changer la clé.

## 4. Organisation du code (`site/revisions.html`)

Tout est dans un seul fichier. Dans la balise `<script>`, dans l’ordre :

1. **`CONFIG`** : prénom et `rewards` (liste de `{need, icon, title, type, text, photo}`). `type` : `"text"`, `"photo"` (champ `photo` : adresse d’image ou data URI) ou `"letter"` (écriture manuscrite).
2. **`Q` / `R` / `I`** : fabriques de questions.
   - `R(question, bonneReponse, [mauvaise1, mauvaise2, mauvaise3], explication)` : la bonne réponse est toujours donnée en premier, elle est mélangée à l’affichage.
   - `I(cleImage, question, bonne, [mauvaises], explication)` : pareil avec une image (clé de l’objet `IMG`).
3. **`SUBJECTS`** : la liste de tous les quiz. Un quiz : `{id, g:"groupe", name:"Groupe · Titre", emoji, sujet?, qs:[...]}`.
   - `g` rattache le quiz à une matière (`stat`, `sd`, `ihm`, `ia`).
   - Le titre affiché dans le menu est la partie après `« · »` du nom.
   - `sujet` : texte affiché au-dessus de toutes les questions du quiz (sorties R, énoncé commun).
4. **Blocs de correction** placés après `SUBJECTS` (voir §6) : `IMG`, association des images, `FIX`, `TRIM`.
5. **`GROUPS`** : les 4 matières (id, nom, emoji, couleur).
6. **Logique** : `pct()`, `gpct()`, `render()`, `startQuiz(id, virt)`, `startExam(groupe)`, `startErrors()`, mode `PREVIEW`.

CSS : variables de couleur sur `:root` (mode clair), adaptées au mode sombre par `prefers-color-scheme`. Polices : Fraunces, Nunito, Caveat (Google Fonts ; sans connexion, polices de secours).

## 5. Ajouter ou modifier un quiz

Exemple, dans `SUBJECTS` :

```js
{id:"ia6", g:"ia", name:"IA · Mon nouveau quiz", emoji:"🧠", qs:[
  R('Question ?', 'Bonne réponse', ['Faux 1','Faux 2','Faux 3'], 'Explication affichée après la réponse.'),
  I('maCle', 'Question avec image ?', 'Bonne', ['A','B','C'], 'Explication.')
]},
```

Pour une nouvelle matière : ajouter une entrée dans `GROUPS` (`{id, name, emoji, c:"#couleur"}`) et mettre `g:"id"` sur ses quiz.

**Conseils appris en cours de route** (important pour la qualité) :
- La bonne réponse ne doit pas être reconnaissable à sa forme : même longueur que les mauvaises, pas plus de parenthèses ni d’exemples. Mettre les détails dans l’explication.
- Chaque question doit contenir toutes les données nécessaires (ou utiliser `sujet`). Un cas raté : une question de calcul qui n’affichait qu’une ligne du tableau R.
- Les mauvaises réponses doivent être plausibles : une inversion, un faux ami, un chiffre proche.

## 6. Images

Les images sont dans l’objet `IMG` (data URI base64) et rattachées aux questions par une clé :
- soit avec `I('cle', ...)`,
- soit par la liste `[["a2023",0,"f2023"], ...]` qui associe (id du quiz, numéro de la question, clé).

Pour intégrer une nouvelle image (Python) :

```python
import base64
data = base64.b64encode(open("mon_image.jpg","rb").read()).decode()
print('"maCle": "data:image/jpeg;base64,' + data + '"')   # à ajouter dans IMG
```

Les images sont cliquables (agrandissement). Conseil : JPEG de 700 à 800 px de large. Pour les schémas simples, préférer du SVG.

## 6 bis. Points à nettoyer (héritage de l’historique de modifications)

- **Entrées mortes** à supprimer sans risque : `sd_old`, `ihm_old`, `glog_old` (anciens quiz génériques) et le champ `_old:[...]` dans l’entrée `stat`. Elles n’apparaissent pas dans le site (elles ne sont dans aucune matière).
- **`FIX` et `TRIM`** : après coup, j’ai corrigé le déséquilibre de longueur des réponses avec un tableau `FIX` appliqué au chargement, puis `TRIM` supprime les parenthèses finales d’explication. Idéalement, il faudrait intégrer ces textes directement dans `SUBJECTS` (le fichier `data/quiz_export.json` contient déjà la version finale) et supprimer `FIX` et `TRIM`.
- Les noms `sd1` à `sd8`, `ia1` à `ia5`, etc. ne sont que des identifiants internes.

## 7. Ce qu’il reste à faire / idées

- **Récompenses** : textes définitifs à relire ; la lettre et le carnet photo sont faits à la main (hors site).
- Suppression des entrées mortes et de `FIX` / `TRIM`.
- Idées proposées : confettis à l’ouverture d’une surprise, compte à rebours avant les examens avec objectif quotidien, défi du jour (5 questions) avec série de jours, fiches de formules par matière, petits messages cachés à chaque palier de 10 %.
- Compléter les images : graphe de f(x) = √(4x + 5), grille de départ du TP A*, etc.
- Questions possibles non faites : problème « carottes, lapins, renards » (TD2 de SD), exercices de calcul longs des corrigés manuscrits.

## 8. Tester

```bash
pip install playwright && playwright install chromium
python tools/test_site.py        # lance un parcours et affiche les erreurs JavaScript
```

(la seule erreur attendue hors ligne : le chargement des polices Google.)

## 9. Remarques

- Les documents dans `sources/` (annales, corrigés, cours) appartiennent à leurs auteurs (école, enseignants). Ils sont pour un usage personnel : ne pas les republier avec le site.
- Les corrigés des systèmes dynamiques sont manuscrits : les réponses ont été **recalculées** (calcul formel) pour vérification. En cas de doute sur une question, comparer avec le corrigé du PDF correspondant.
- Pour MinMax (quiz `ia3`), le sens de lecture (adversaire puis ordinateur) est précisé dans l’énoncé ; vérifier avec le corrigé de l’enseignant si besoin.

## V3
Données finales intégrées directement, défi quotidien de cinq questions (hors score global), série locale, fiches synthétiques, confettis et adaptations mobiles. La clé de sauvegarde reste identique. Voir AUDIT.md pour les limites de validation. Le test navigateur a été tenté mais bloqué par la politique Chromium de l'environnement de création ; validation mobile réelle à terminer.

## V4
Trois onglets. Les PDF sont dans site/pdf et sources : conserver le dossier complet. Les corrections SD 2022–2024 sont indicatives et partielles, issues des quiz, non vérifiées contre les scans.
