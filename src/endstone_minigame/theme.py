"""DA commune ObiDev pour tous les plugins Endstone.

Centralise les couleurs, symboles et helpers visuels (prefix, titres,
actionbar, barres de progression, sons) pour garder un rendu identique
d'un plugin a l'autre.
"""

DARK = "§8"
GRAY = "§7"
WHITE = "§f"
AQUA = "§b"
GREEN = "§a"
YELLOW = "§e"
GOLD = "§6"
RED = "§c"
PINK = "§d"
BOLD = "§l"
RESET = "§r"

ARROW = "»"
BULLET = "•"
DIAMOND = "◆"
CHECK = "✔"
CROSS = "✖"

BAR_ON = "█"
BAR_OFF = "░"


def prefix(game: str = "MiniGame") -> str:
    """Prefixe unifie commun a tous les plugins."""
    return f"{DARK}[{AQUA}{DIAMOND} {WHITE}{game}{DARK}] {RESET}"


def ok(text: str) -> str:
    return f"{GREEN}{CHECK} {text}"


def err(text: str) -> str:
    return f"{RED}{CROSS} {text}"


def info(text: str) -> str:
    return f"{GRAY}{BULLET} {text}"


def bar(value, total, length: int = 20) -> str:
    """Barre de progression coloree (vert > jaune > rouge) qui se vide."""
    if total <= 0:
        total = 1
    ratio = max(0.0, min(1.0, value / total))
    filled = int(round(ratio * length))
    color = GREEN if ratio > 0.5 else (YELLOW if ratio > 0.2 else RED)
    return f"{DARK}[{color}{BAR_ON * filled}{DARK}{BAR_OFF * (length - filled)}{DARK}]"


def actionbar(player, text: str) -> None:
    try:
        player.send_tip(text)
    except Exception:
        pass


def title(player, top: str, bottom: str = "", fade_in: int = 0, stay: int = 20, fade_out: int = 10) -> None:
    try:
        player.send_title(top, bottom, fade_in, stay, fade_out)
    except Exception:
        pass


def sound(server, player_name: str, sound_name: str = "random.orb", volume: float = 1.0, pitch: float = 1.0) -> None:
    """Joue un son a la position du joueur."""
    try:
        player = server.get_player(player_name)
        if player is None:
            return
        loc = player.location
        sender = getattr(server, "command_sender", None)
        if sender is None:
            return
        server.dispatch_command(
            sender,
            f'playsound {sound_name} "{player_name}" '
            f"{loc.x:.2f} {loc.y:.2f} {loc.z:.2f} {volume} {pitch}",
        )
    except Exception:
        pass
