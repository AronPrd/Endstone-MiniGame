from endstone.plugin import Plugin
from endstone.command import Command, CommandSender
from endstone.event import event_handler, PlayerQuitEvent

from endstone_minigame.updater import run_auto_update
from endstone_minigame.matchmaking import MatchmakingManager

__version__ = "1.0.2"


class MiniGamePlugin(Plugin):
    prefix = "MiniGame"
    api_version = "0.11"

    commands = {
        "join": {
            "description": "Rejoindre la file d'un mini-jeu.",
            "usages": ["/join <game>"],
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
                "/mm create <game> <plugin> [nom]",
                "/mm delete <game>",
                "/mm setlobby <game>",
                "/mm sethub",
                "/mm maintenance <game> <on|off>",
                "/mm set <game> <key> <value>",
                "/mm start <game>",
                "/mm stop <game>",
                "/mm list",
                "/mm reload",
            ],
            "permissions": ["matchmaking.command.mm"],
        },
    }

    permissions = {
        "matchmaking.command.join": {"description": "Rejoindre un jeu.", "default": True},
        "matchmaking.command.leave": {"description": "Quitter.", "default": True},
        "matchmaking.command.mm": {"description": "Gestion matchmaking.", "default": False},
        "matchmaking.admin": {"description": "Admin matchmaking.", "default": False},
    }

    def on_load(self) -> None:
        run_auto_update()

    def on_enable(self) -> None:
        self.mm = MatchmakingManager(self)
        self.register_events(self)
        self.server.scheduler.run_task(self, self.mm.monitor, delay=20, period=100)
        self.logger.info(f"Endstone-MiniGame active (v{__version__})")

    def on_disable(self) -> None:
        try:
            self.server.scheduler.cancel_tasks(self)
        except Exception:
            pass
        run_auto_update()
        self.logger.info("Endstone-MiniGame desactive")

    def on_command(self, sender: CommandSender, command: Command, args: list) -> bool:
        return self.mm.on_command(sender, command, args)

    @event_handler
    def on_player_quit(self, event: PlayerQuitEvent) -> None:
        self.mm.on_quit(event.player.name)
