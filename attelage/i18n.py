"""English by default, French when the system is in French. Keys are the English texts."""
import os
import sys

FR = {
    "Working": "Au travail", "Waiting for you": "T'attend", "Done": "Terminé", "Error": "Erreur", "Idle": "Au repos",
    "{who} needs you": "{who} a besoin de toi", "{who} is done": "{who} a fini", "{who} hit an error": "{who} a une erreur",
    "Approval or answer needed": "Il attend ton accord ou ta réponse", "Finished in {time}": "Terminé en {time}",
    "It stopped before the end": "Il s'est arrêté avant la fin",
    "No session in progress": "Aucune session en cours", "Companion": "Compagnon", "Size": "Taille",
    "Notifications": "Notifications", "Sound": "Son", "Back to the corner": "Remettre dans le coin",
    "Clear the current state": "Oublier l'état actuel", "Quit": "Couper",
    "Planned changes in {path}": "Changements prévus dans {path}",
    "Everything already in this file is kept.": "Tout ce qui existe déjà dans ce fichier est conservé.",
    "{name}: save these changes?": "{name} : j'enregistre ces changements ?", " [y/N] ": " [o/N] ",
    "{name}: nothing was changed.": "{name} : rien n'a été modifié.",
    "{name}: already connected.": "{name} : déjà branché.",
    "{name}: connected ({path})": "{name} : branché ({path})",
    "Backup of the previous file: {path}": "Copie de l'ancien fichier : {path}",
    "I won't touch {path}: {why}.": "Je ne touche pas à {path} : {why}.",
    "it changed in the meantime, run the command again": "il a changé entre-temps, relance la commande",
    "No supported CLI was found. Supported: {names}.": "Aucun outil compatible trouvé. Compatibles : {names}.",
    "Not found, skipped: {names}": "Pas trouvés, ignorés : {names}",
    "The companion is here. Drag it anywhere; right-click for the menu.": "Le compagnon est là. Glisse-le où tu veux ; clic droit pour le menu.",
    "The companion is already running.": "Le compagnon est déjà là.",
    "The companion is not running.": "Le compagnon est coupé.",
    "Stopped. The hooks stay in place but do nothing.": "Coupé. Les hooks restent en place mais ne font plus rien.",
    "Not installed yet. Run: python -m attelage install": "Pas encore installé. Lance : python -m attelage install",
    "The window did not open. Details, if any: {path}": "La fenêtre ne s'est pas ouverte. Détail éventuel : {path}",
    "The companion does not respond.": "Le compagnon ne répond pas.",
    "Commands:": "Commandes :", "Remove these lines and uninstall?": "Je retire ces lignes et je désinstalle ?",
    "Delete {path}?": "Je supprime {path} ?", "Nothing to uninstall.": "Rien à désinstaller.",
    "Uninstalled. Your own hooks and settings are intact.": "Désinstallé. Tes propres hooks et réglages sont intacts.",
    "Some files are left to delete by hand in {path}": "Il reste des fichiers à supprimer à la main dans {path}",
    "Nothing was changed.": "Rien n'a été modifié.",
    "Unknown companion: {name}. Available: {names}": "Compagnon inconnu : {name}. Disponibles : {names}",
    "Unknown CLI: {name}. Supported: {names}": "Outil inconnu : {name}. Compatibles : {names}",
    "Companion: {name}": "Compagnon : {name}", "running": "actif", "stopped": "coupé",
    "connected": "branché", "not connected": "non branché", "not found": "pas trouvé",
    "Today": "Aujourd'hui", "Last 7 days": "7 derniers jours", "{n} tasks, {time} of agent work": "{n} tâches, {time} de travail des agents",
    "No finished task yet.": "Aucune tâche terminée pour l'instant.",
    "Start at login: {v}": "Lancement à l'ouverture de session : {v}", "on": "oui", "off": "non",
    "Unknown setting: {name}. Available: {names}": "Réglage inconnu : {name}. Disponibles : {names}",
    "Invalid value for {name}: {value}": "Valeur invalide pour {name} : {value}",
    "Python 3.8 or newer is required.": "Il faut Python 3.8 ou plus récent.",
    "Apple's command line tools are missing. Run \"xcode-select --install\", then try again.": "Il manque les outils de ligne de commande d'Apple. Lance « xcode-select --install », puis recommence.",
    "This Python has no Tkinter. Use the one from python.org.": "Ce Python n'a pas Tkinter. Utilise celui de python.org.",
    "Tkinter is missing. Install it, then try again:": "Il manque Tkinter. Installe-le, puis recommence :",
    "No X11 display (DISPLAY is empty). Run this from your desktop; on Wayland, XWayland is required.": "Pas d'affichage X11 (DISPLAY est vide). Lance la commande depuis ton bureau ; sous Wayland, il faut XWayland.",
    "The window could not be compiled:": "La fenêtre n'a pas pu être compilée :",
    "Codex: at the next start, Codex asks to review the new hooks. Trust them (or use /hooks), otherwise they are skipped.":
        "Codex : au prochain démarrage, Codex demande de vérifier les nouveaux hooks. Approuve-les (ou passe par /hooks), sinon ils sont ignorés.",
    "{name} {v} is too old (needs {need}). Run: attelage update": "{name} {v} est trop ancien (il faut {need}). Lance : attelage update",
    "{name} {v} is too old: run attelage update": "{name} {v} est trop ancien : lance attelage update",
    "{name} {v}: connection to refresh, run attelage update": "{name} {v} : branchement à refaire, lance attelage update",
    "{name} {v} is newer than what Attelage knows: if it stays silent, run attelage update": "{name} {v} est plus récent que ce qu'Attelage connaît : s'il reste muet, lance attelage update",
    "{name} {v} is newer than what Attelage was checked with. It should work; if not: attelage update": "{name} {v} est plus récent que les versions vérifiées avec Attelage. Ça devrait marcher ; sinon : attelage update",
    "{name}: update it the way you installed it.": "{name} : mets-le à jour comme tu l'as installé.",
    "{name}: in use right now. Close its sessions, then run: attelage update": "{name} : en cours d'utilisation. Ferme ses sessions, puis lance : attelage update",
    "{name}: the update failed ({why}).": "{name} : la mise à jour a échoué ({why}).",
    "{name}: update it now?": "{name} : je le mets à jour maintenant ?", "update it now?": "je le mets à jour maintenant ?",
    "install it?": "je l'installe ?", "update available": "mise à jour disponible", "version unknown": "version inconnue",
    "too old, needs {need}": "trop ancien, il faut {need}", "connection to refresh": "branchement à refaire",
    "newer than checked": "plus récent que vérifié", "installed": "installé", "latest": "dernière",
    "To fix or update: attelage update": "Pour réparer ou mettre à jour : attelage update",
    "Attelage: could not reach GitHub, this step is skipped.": "Attelage : GitHub ne répond pas, je saute cette étape.",
    "The download failed: {why}": "Le téléchargement a échoué : {why}",
    "No connected CLI. Run: attelage install": "Aucun outil branché. Lance : attelage install",
    "Checking the connections...": "Vérification des branchements...",
    "Agent counter": "Compteur d'agents", "and {n} more": "et {n} de plus", "{n} other(s) in progress": "{n} autre(s) en cours",
    "Claude Code: the Interrupt event needs {need}, so after Esc the companion keeps working until your next message.": "Claude Code : l'événement Interrupt demande la version {need} ; après Échap, le compagnon continue donc jusqu'à ton prochain message.",
    "Hooks are turned off in {path} (disableAllHooks).": "Les hooks sont désactivés dans {path} (disableAllHooks).",
    "Restart the sessions that were already open in these CLIs.": "Relance les sessions déjà ouvertes dans ces outils.",
    "All good.": "Tout va bien.", "{n} problem(s) found.": "{n} problème(s) trouvé(s).",
    "Preview only, nothing was changed.": "Simple aperçu, rien n'a été modifié.",
    "Not a valid companion: {why}": "Compagnon invalide : {why}",
}
_language = None


def set_language(code):
    global _language
    _language = code if code in ("en", "fr") else system_language()


def system_language():
    if sys.platform == "win32":
        try:
            import ctypes
            return "fr" if ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF == 0x0C else "en"
        except (AttributeError, OSError):
            return "en"
    code = next((os.environ[v] for v in ("LC_ALL", "LC_MESSAGES", "LANG") if os.environ.get(v)), "")
    if not code and sys.platform == "darwin":
        import subprocess
        try:
            code = subprocess.run(["defaults", "read", "-g", "AppleLocale"], capture_output=True, text=True, timeout=5).stdout
        except (OSError, subprocess.SubprocessError):
            pass
    return "fr" if code.lower().startswith("fr") else "en"


def language():
    if _language is None:
        set_language(None)
    return _language


def _(text, **values):
    if language() == "fr":
        text = FR.get(text, text)
    return text.format(**values) if values else text


def duration(seconds):
    seconds = int(seconds)
    if seconds < 60:
        return "%d s" % seconds
    if seconds < 3600:
        return "%d min" % (seconds // 60) + (" %02d s" % (seconds % 60) if seconds < 600 and seconds % 60 else "")
    return "%d h %02d" % (seconds // 3600, seconds % 3600 // 60)
