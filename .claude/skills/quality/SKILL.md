---
name: quality
description: Contrôles qualité des chants de Nocturnale Romanum (bibliothèque tooling/quality) : lancer les checks sur les gabc (_marteo, base ou tous), les classer par lot, ajouter un check ou une règle (syllabation, exception de verset, différence d'EUOUAE), traiter les faux positifs signalés par marteo, régénérer le rapport sur les mélodies des versets de répons. À utiliser dès qu'il est question de quality check, de vérification ou d'audit des gabc de NR, de repetenda, d'astérisque, d'EUOUAE, de ob/cb, de syllabation ou de mélodie des versets.
---

# Contrôles qualité de Nocturnale Romanum

La bibliothèque est dans `tooling/quality/` (dépôt `Nocturnale-Romanum/tooling`, branche `main`). Elle lit les gabc du dépôt NR voisin, `../liber-responsorialis/nocturnale-romanum/gabc/` (option `--repo` pour un autre chemin). `quality/README.md` est la référence technique : commandes, tableau des checks. Ce skill donne en plus le mode de travail et les décisions de marteo.

## Lancer

```
cd tooling
python3 -m quality                       # tous les checks sur gabc/*_marteo.gabc
python3 -m quality --by-category         # regroupés par check et par lot, avec les effectifs
python3 -m quality --check repetenda     # un seul check (--check se répète)
python3 -m quality --set base            # <ID>.gabc sans _<contributeur> ; aussi : marteo (défaut), all
python3 -m quality FICHIER...            # des fichiers précis
python3 -m quality.versets -o versets-repons.html   # rapport sur les versets de répons
```

Avant de lancer, mettre à jour le dépôt NR (`git pull --ff-only`). Une autre session Claude partage ce dépôt et y laisse parfois des `_marteo` temporaires non suivis, qui bloquent le pull. **Ne pas y toucher.** Lancer alors sur l'état local et dire à marteo que le dépôt est en retard. Leurs signalements sont réels : ne pas les écarter, c'est le signe que le check fonctionne.

## Mode de travail (consignes de marteo)

- **Tout contrôle demandé devient un check de la bibliothèque**, jamais un script jetable. Il faut aussi une ligne dans le tableau du README.
- **Les rapports sont générés de façon déterministe** par un script committé. Le LLM n'écrit que le texte fixe du gabarit.
- **Faux positif signalé par marteo** : chercher d'abord une règle générale et les autres cas qu'elle couvre, puis les montrer à marteo. Si c'est un cas isolé, l'ajouter à la liste d'exceptions du check, avec sa raison. Une exception reste visible dans le rapport, elle ne disparaît pas.
- **Signalements** : les classer par lot (`CATEGORIES` du check), du plus mécanique au plus délicat. Donner la liste quand marteo veut chercher des faux positifs. Ne corriger les gabc que sur sa demande : les corrections de `gabc/*_marteo.gabc` passent par une PR dans le dépôt NR (voir le `CLAUDE.md` de NR).
- **Commits** : en anglais, directement sur `main` de tooling, puis push. N'ajouter que les fichiers de `quality/` ou de ce skill : d'autres sessions laissent des modifications locales ailleurs dans tooling.
- **Réponses** : en français. Chaque code de pièce cité est un lien `https://nocturnale.marteo.fr/chant/<code>`.

## Ajouter un check

Créer `quality/checks/<nom>.py` avec `NAME`, `DESCRIPTION` et `check(text)`, qui produit `(offset, message)` ou `(offset, message, catégorie)`. Ajouter éventuellement `CATEGORIES = [(clé, libellé), …]` dans l'ordre des lots. Enregistrer le check dans `checks/__init__.py` et l'ajouter au README. Utilitaires partagés dans `quality/gabc.py` : `split_header`, `header_field`, `nabc_snippets`, `last_clef`, `to_c4`, `words` (mots découpés en syllabes), `line_col`.

## Les checks et les décisions de marteo

- **`ob-cb`** : tout `ob` du NABC est fermé par un `cb`.
- **`euouae`** (antiennes) : un seul `<eu>…</eu>`, dont le texte est `E U O U A E.` ou `Et sic finiátur.`. Sa mélodie, ramenée en c4, doit être celle de la différence indiquée par `mode:`. La table `DIFFERENTIAE` a été construite d'après l'état des `_marteo` de novembre 2026, après la PR #533. `</eu>` placé juste après le dernier `E.` est accepté, car Gregorio le lit correctement. `E` et `irreg.` ont la même mélodie : le choix du libellé est en attente de marteo.
- **`repetenda`** (répons) : la reprise qui suit chaque `V/` commence par le `<sp>` de l'endroit cité du répons (`*`, `+`, `‡`, `¶`, ou `R/` pour le début). Elle reprend le répons syllabe par syllabe : texte, GABC (sans les sauts de ligne) et NABC (sans `lse<n>`, sans les hauteurs `h?`, sans `ob`/`cb`, sans les espacements `` ` `` et `/`). Elle finit par un point.
  - Accepté : un `<sp>+</sp>` seul après le verset (reprise non écrite).
  - Une reprise en pur texte, collée au Gloria Patri (`Sanct{o}. <sp>+</sp> Pasce.(ed.. ::)`), n'est vérifiée que pour son marqueur, son texte et son point.
  - Lots : `period`, `cb-in-gabc`, `nabc-missing`, `syllables`, `engraving` (mêmes hauteurs), `nabc`, `melody` (autres hauteurs), `structure`. Marteo a confirmé que tout ce que ces lots signalent est une anomalie.
- **`asterisk`** (antiennes, répons, invitatoires ; pas les psaumes, hymnes ni oraisons) : la pièce a un `<sp>*</sp>`. S'il touche une barre, il est collé dessous : `<sp>*</sp>(,)`, et non `(,) <sp>*</sp>` ni `<sp>*</sp> (,)`. Aucune règle de placement pour les invitatoires. Lots : `missing` (aucun astérisque), `bare` (`*` écrit sans `<sp></sp>`), `after-bar`, `space`.
- **`syllabification`** : liste `RULES` de `checks/syllabification.py`. Un motif s'écrit en lettres minuscules sans accents ; `-` marque la coupe obligatoire et aucune autre coupe n'est permise dans le motif ; `^` et `$` sont des ancres. Seuls les mots en au moins deux syllabes sont vérifiés. Règle actuelle : `^pas-ch` (Pas-cha, Pas-chæ, pas-chá-li…, comme la majorité des usages ; décision de marteo, commit NR 0171feae). Ajouter ici chaque règle de syllabation que donne marteo.
- **`ae-oe`** : les diphtongues s'écrivent `æ` et `œ`, jamais `ae` ou `oe` dans une même syllabe (le tréma de `Noë` et la coupe `Is-ra-el` marquent un hiatus). `æ` est la norme (`cælum`, pas `cœlum`). `œ` seulement dans les radicaux de `STEMS` (`checks/ae_oe.py`) ; le radical le plus long l'emporte. Décisions de marteo (11 décembre 2026) : `œ` pour `cœp-`, `pœn-` (pœna), `fœd-`, `cœn-`, `cœt-`, `obœd-`, `fœn-`, `fœcund-`, `prœl-` ; `æ` pour `pænit-` (pænitentia, pænitet), `mær-` (mæror, mæret), `cæl-`. Lots : `digraph`, `oe`, `ae`.
- **`name-ascii`** : l'en-tête `name:` est en ASCII pur pour qu'on puisse le chercher : ni accent ni ligature (`caelo`, `Praecursor`, `ingreditur`), sauf `ë` pour marquer un hiatus (`Raphaëlis`). Le check `ae-oe` ne lit donc que le corps du gabc, pas les en-têtes.
- **Rapport `quality.versets`** (répons) : chaque verset est coupé à ses barres `;` et `:`. On calcule le squelette de chaque partie : notes ramenées en c4, notes répétées et motifs de récitation fusionnés. Un squelette partagé par au moins 4 versets du même mode est une forme standard.
  - Un verset de plus de deux incises est un « verset long » : l'incise initiale et les incises centrales peuvent finir sur une cadence provisoire, et les centrales commencer sans intonation. Leurs écarts ne sont pas signalés (faux positif de 5GN3R1).
  - Une moitié plus courte que 90 % des moitiés standard de son mode peut omettre le début de la formule (faux positif de 0118N1R2).
  - Le mode 6 n'a pas vraiment de mélodie standard, seulement des cadences typiques.
  - Exceptions acceptées : `EXCEPTIONS` de `versets.py` (0106N3R2, dernière syllabe du verset propre à la pièce).
  - Une section liste les versets qui suivent les formules d'un autre mode que celui de leur en-tête (« Mode à vérifier »).
  - Page publiée : https://claude.ai/artifact/9Pmkpt1q4n1Senoiy2QTyM. Republier à la même adresse après régénération.

## État au 3 décembre 2026 (signalements en attente, à traiter plus tard par lots)

Effectifs sur les `_marteo` locaux (dépôt NR en retard de 3 commits, fichiers temporaires de l'autre session présents) :

- `ob-cb` : 3 ;
- `repetenda` : 62, dont 20 `engraving`, 16 `nabc`, 9 `syllables`, 6 `nabc-missing`, 5 `period`, 3 `structure`, 2 `melody`, 1 `cb-in-gabc` ;
- `asterisk` : 36, dont 15 `missing`, 13 `after-bar`, 6 `space`, 2 `bare` ;
- `syllabification` : 0 ;
- `ae-oe` (ajouté le 11 décembre) : 17, dont 6 `digraph`, 9 `oe`, 2 `ae` ;
- `name-ascii` (ajouté le 11 décembre) : 1 (A4N3R3, `ingréditur`) ;
- marteo veut corriger ces lots lors d'une passe qualité finale, quand l'ouvrage sera prêt, pas avant ;
- `euouae` : 0 sur les `_marteo` ; 15 sur les fichiers de base, que la PR #533 n'a pas corrigés ;
- rapport des versets : 20 écarts isolés, 37 récurrents, 11 versets « mode à vérifier ».

Marteo examine encore les écarts du rapport des versets et peut signaler d'autres faux positifs. Aucune correction des gabc n'a encore été lancée pour ces lots.
