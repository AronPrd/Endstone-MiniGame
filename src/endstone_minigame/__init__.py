from endstone.plugin import Plugin
from endstone.command import Command, CommandSender
from endstone.event import event_handler, PlayerQuitEvent

from endstone_minigame.updater import run_auto_update
from endstone_minigame.matchmaking import MatchmakingManager

__version__ = "1.2.0"

YELLOW = "\033[33m"
GREEN = "\033[32m"
ORANGE = "\033[38;5;208m"
RED = "\033[31m"
RESET = "\033[0m"


class MiniGamePlugin(Plugin):
    name = "MiniGame"
    version = __version__
    prefix = "MiniGame"
    api_version = "0.11"
    description = "Plugin de matchmaking configurable : jeux, lobby, hub et maintenance."

    commands = {
        "join": {
            "description": "Rejoindre la file d'un mini-jeu.",
            "usages": ["/join <jeu: str>"],
            "permissions": ["matchmaking.command.join"],
        },
        "leave": {
            "description": "Quitter la file ou la partie en cours.",
            "usages": ["/leave"],
            "permissions": ["matchmaking.command.leave"],
        },
        "mm": {
            "description": "Gestion des mini-jeux.",
            "usages": [
                "/mm create <jeu: str> <plugin: str> [nom: str]",
                "/mm delete <jeu: str>",
                "/mm setlobby <jeu: str>",
                "/mm sethub",
                "/mm maintenance <jeu: str> <etat: str>",
                "/mm set <jeu: str> <reglage: message>",
                "/mm start <jeu: str>",
                "/mm stop <jeu: str>",
                "/mm list",
                "/mm reload",
            ],
            "permissions": ["matchmaking.command.mm"],
        },
    }

    permissions = {
        "matchmaking.command.join": {"description": "Rejoindre un jeu.", "default": True},
        "matchmaking.command.leave": {"description": "Quitter.", "default": True},
        "matchmaking.command.mm": {"description": "Gestion matchmaking.", "default": "op"},
        "matchmaking.admin": {"description": "Admin matchmaking.", "default": "op"},
    }

    def on_load(self) -> None:
        run_auto_update()

    def on_enable(self) -> None:
        self.logger.info(f"{YELLOW}[MiniGame] Activation de MiniGame v{__version__}...{RESET}")
        self.mm = MatchmakingManager(self)
        self.register_events(self)
        self.server.scheduler.run_task(self, self.mm.monitor, delay=20, period=100)
        self.logger.info(f"{GREEN}[MiniGame] Active avec succes (v{__version__}).{RESET}")

    def on_disable(self) -> None:
        try:
            self.server.scheduler.cancel_tasks(self)
        except Exception as exc:
            self.logger.warning(f"{RED}[MiniGame] Erreur a l'arret des taches: {exc}{RESET}")
        run_auto_update()
        self.logger.info(f"{ORANGE}[MiniGame] Desactive (v{__version__}).{RESET}")

    def on_command(self, sender: CommandSender, command: Command, args: list) -> bool:
        if command.name == "mm" and args and args[0].lower() == "set":
            return self._cmd_set(sender, args[1:])
        return self.mm.on_command(sender, command, args)

    def _cmd_set(self, sender: CommandSender, args: list) -> bool:
        if not sender.has_permission("matchmaking.command.mm"):
            sender.send_message("§cTu n'as pas la permission d'utiliser cette commande.")
            return True
        if len(args) < 2:
            sender.send_message("§cUtilisation : /mm set <jeu> <cle> <valeur>")
            return True
        game = self.mm.games.get(args[0].lower())
        if game is None:
            sender.send_message(f"§cJeu inconnu : {args[0]}")
            return True
        rest = " ".join(args[1:]).strip()
        if " " not in rest:
            sender.send_message("§cUtilisation : /mm set <jeu> <cle> <valeur>")
            return True
        key, value = rest.split(" ", 1)
        key = key.strip()
        value = value.strip()
        if key in ("min_players", "max_players", "countdown_seconds"):
            try:
                value = int(value)
            except ValueError:
                sender.send_message(f"§cValeur invalide pour {key} : {value}")
                return True
        elif key == "display_name":
            value = value
        else:
            sender.send_message(f"§cRéglage inconnu : {key}. Utilise : min_players, max_players, countdown_seconds, display_name.")
            return True
        setattr(game, key, value)
        self.mm.save_config()
        sender.send_message(f"§a{game.id}.{key} = §e{getattr(game, key)}")
        return True

    @event_handler
    def on_player_quit(self, event: PlayerQuitEvent) -> None:
        self.mm.on_quit(event.player.name)
