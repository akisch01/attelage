<p align="center"><img src="assets/hero.gif" alt="Huit compagnons en pixel art au travail : âne, chat, robot, dragon, fusée, pingouin, hibou et grenouille" width="860"></p>

<p align="center"><b>Des compagnons animés pour tes outils d'IA en ligne de commande.</b><br>
Lance un prompt et passe à autre chose : ton compagnon travaille quand ton IA travaille, te regarde quand elle a besoin de toi, et fait la fête quand elle a fini.</p>

<p align="center"><a href="README.md">English</a> · <a href="docs/how-it-works.md">Fonctionnement</a> · <a href="docs/creating-a-companion.md">Créer un compagnon</a> · <a href="CONTRIBUTING.md">Contribuer</a> (en anglais)</p>

## En action

<p align="center"><img src="assets/demo-fr.gif" alt="Deux sessions Claude Code au travail : le chat tape au clavier, s'arrête et te regarde quand l'une attend un accord, puis fait la fête quand les deux ont fini" width="860"></p>

<p align="center"><sub>Le vrai Attelage à côté du vrai Claude Code, avec une tâche d'exemple, en accéléré.</sub></p>

Un coup d'œil suffit pour savoir où en est ton IA :

<p align="center"><img src="assets/states-fr.gif" alt="Les cinq états de l'âne : au travail, t'attend, terminé, erreur, au repos" width="860"></p>

## Pourquoi

Un agent met plusieurs minutes. Tu passes à autre chose, et tu découvres en revenant qu'il attendait un « oui » depuis un quart d'heure. Attelage garde un petit personnage animé dans un coin de l'écran, au-dessus de tout le reste, branché sur les hooks officiels de tes outils. Un coup d'œil suffit.

- **Un seul compagnon pour tous les outils et toutes les sessions.** Le plus urgent passe devant : attente, puis erreur, puis fin, puis travail.
- **Des notifications utiles** : quel outil, quel projet, combien de temps. Les tâches courtes restent silencieuses.
- **Discret.** Transparent, déplaçable, il ne prend jamais le clavier et laisse passer les clics dans ses zones vides.
- **Privé.** Le compagnon ne va jamais en ligne : aucun modèle n'est appelé, aucune télémétrie. Tes prompts et ton code ne sont ni enregistrés ni transmis.
- **Soigneux avec tes réglages.** Tu vois les changements avant, chaque fichier est sauvegardé, et la désinstallation rend les originaux.
- **Aucune dépendance.** La bibliothèque standard de Python, et c'est tout.

## Installer

Il faut Python 3.8 ou plus. Sur Mac, aussi les outils d'Apple (`xcode-select --install`) ; sur Linux, Tkinter (`sudo apt install python3-tk`).

### Demande à ton IA

Colle ceci dans Claude Code, Codex, Gemini ou un autre agent :

> Installe-moi https://github.com/akisch01/attelage : lis son AGENTS.md et suis-le.

Il détecte tes outils, te montre ce qui va changer, et lance le compagnon une fois que tu es d'accord.

### À la main

```bash
git clone https://github.com/akisch01/attelage
cd attelage
python3 run.py install      # Windows : py run.py install
```

L'installateur fait sa propre copie : tu peux ensuite supprimer le dossier.

### En plugin Claude Code

```
/plugin marketplace add akisch01/attelage
/plugin install attelage@attelage
/attelage:setup
```

## Plusieurs agents en même temps

<p align="center"><img src="assets/agents-fr.png" alt="Deux sessions : l'une attend un accord, l'autre travaille. Au-dessus du chat, une étiquette jaune ?1 et une bleue ▶1" width="860"></p>

Le compagnon joue l'état le plus urgent : **il t'attend, puis erreur, puis terminé, puis au travail**. Dès deux agents occupés, des étiquettes les comptent au-dessus de lui :

| Étiquette | Sens |
|---|---|
| Jaune `?` | agents qui t'attendent |
| Rouge `!` | agents arrêtés par une erreur |
| Verte `✓` | agents qui viennent de finir |
| Bleue `▶` | agents au travail |

Un agent au repos ne compte pas. Un clic droit montre chacun, avec son projet et sa durée :

<p align="center"><img src="assets/menu-fr.png" alt="Le menu du clic droit liste les deux sessions, puis les réglages" width="420"></p>

Pour cacher les étiquettes : `attelage config counter off`.

## Versions

Les outils changent vite, et une nouvelle version peut casser un branchement. `attelage versions` dit où en est chacun, et `attelage update` répare ce qui doit l'être, en demandant avant chaque étape.

<p align="center"><img src="assets/versions-fr.png" alt="attelage versions : version installée et dernière version de chaque outil, tout est ok" width="620"></p>

Tant qu'il est ouvert, le compagnon surveille aussi les versions installées et te prévient.

## Commandes

| Commande | Effet |
|---|---|
| `attelage start` / `stop` | Ouvre ou ferme le compagnon. Fermé, les hooks ne font rien. |
| `attelage companion [nom]` | Liste les compagnons, ou change le tien : `donkey`, `cat`, `robot`, `dragon`, `rocket`, `penguin`, `owl`, `frog`. |
| `attelage demo` | Montre les cinq états. |
| `attelage status` | Sessions en cours et outils branchés. |
| `attelage stats` | Temps de travail de tes agents, par outil et par projet. |
| `attelage versions` | Version installée et dernière version de chaque outil, et si Attelage marche avec (`--offline` pour ne pas chercher en ligne). |
| `attelage update` | Met à jour Attelage, les outils que tu acceptes, et leurs branchements. |
| `attelage config [nom] [valeur]` | Réglages : `notifications`, `notify_after` (secondes), `sound`, `counter`, `zoom`, `language`, `history`, `autostart`. |
| `attelage doctor` | Vérifie que tout marche. |
| `attelage uninstall` | Retire tout et rend tes fichiers. |

Si `attelage` seul n'est pas reconnu, utilise la commande complète affichée à la fin de l'installation.

Outils compatibles : Claude Code, Codex CLI, Gemini CLI, GitHub Copilot CLI, OpenCode, Snowflake Cortex Code et Antigravity. Les [limites de chacun](README.md#supported-clis) sont dans le README anglais.

## Licence

Code : [MIT](LICENSE). Dessins : [CC BY 4.0](LICENSE-ART.md), à créditer « Kokou Akpo, Attelage ». Projet indépendant, sans lien avec les éditeurs des outils pris en charge.
