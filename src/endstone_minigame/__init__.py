from endstone.plugin import Plugin
from endstone.command import Command, CommandSender
from endstone.event import event_handler, PlayerQuitEvent

from endstone_minigame.updater import run_auto_update
from endstone_minigame.matchmaking import MatchmakingManager

__version__ = "2.0.0"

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
    description = "Configurable matchmaking plugin: games, lobby, hub and maintenance."

    commands = {
        "join": {
            "description": "Join a mini-game queue.",
            "usages": ["/join <game: str>"],
            "permissions": ["matchmaking.command.join"],
        },
        "leave": {
            "description": "Leave the queue.",
            "usages": ["/leave"],
            "permissions": ["matchmaking.command.leave"],
        },
        "mm": {
            "description": "Manage mini-games.",
            "usages": [
                "/mm create <game: str> <plugin: str> [name: str]",
                "/mm delete <game: str>",
                "/mm setlobby <game: str>",
                "/mm sethub",
                "/mm maintenance <game: str> <state: str>",
                "/mm set <game: str> <setting: message>",
                "/mm start <game: str>",
                "/mm stop <game: str>",
                "/mm list",
                "/mm reload",
            ],
            "permissions": ["matchmaking.command.mm"],
        },
    }

    permissions = {
        "matchmaking.command.join": {"description": "Join a game.", "default": True},
        "matchmaking.command.leave": {"description": "Leave a queue.", "default": True},
        "matchmaking.command.mm": {"description": "Matchmaking management.", "default": "op"},
        "matchmaking.admin": {"description": "Matchmaking admin.", "default": "op"},
    }

    def on_load(self) -> None:
        run_auto_update()

    def on_enable(self) -> None:
        self.logger.info(f"{YELLOW}[MiniGame] Enabling MiniGame v{__version__}...{RESET}")
        self.mm = MatchmakingManager(self)
        self.register_events(self)
        self.server.scheduler.run_task(self, self.mm.monitor, delay=20, period=100)
        self.logger.info(f"{GREEN}[MiniGame] Enabled successfully (v{__version__}).{RESET}")

    def on_disable(self) -> None:
        try:
            self.server.scheduler.cancel_tasks(self)
        except Exception as exc:
            self.logger.warning(f"{RED}[MiniGame] Error while stopping tasks: {exc}{RESET}")
        run_auto_update()
        self.logger.info(f"{ORANGE}[MiniGame] Disabled (v{__version__}).{RESET}")

    def on_command(self, sender: CommandSender, command: Command, args: list) -> bool:
        if command.name == "mm" and args and args[0].lower() == "set":
            return self._cmd_set(sender, args[1:])
        return self.mm.on_command(sender, command, args)

    def _cmd_set(self, sender: CommandSender, args: list) -> bool:
        if not sender.has_permission("matchmaking.command.mm"):
            sender.send_message("§cYou do not have permission to use this command.")
            return True
        if len(args) < 2:
            sender.send_message("§cUsage: /mm set <game> <key> <value>")
            return True
        game = self.mm.games.get(args[0].lower())
        if game is None:
            sender.send_message(f"§cUnknown game: {args[0]}")
            return True
        rest = " ".join(args[1:]).strip()
        if " " not in rest:
            sender.send_message("§cUsage: /mm set <game> <key> <value>")
            return True
        key, value = rest.split(" ", 1)
        key = key.strip()
        value = value.strip()
        if key in ("min_players", "max_players", "countdown_seconds"):
            try:
                value = int(value)
            except ValueError:
                sender.send_message(f"§cInvalid value for {key}: {value}")
                return True
        elif key == "display_name":
            value = value
        else:
            sender.send_message(f"§cUnknown setting: {key}. Use: min_players, max_players, countdown_seconds, display_name.")
            return True
        setattr(game, key, value)
        self.mm.save_config()
        sender.send_message(f"§a{game.id}.{key} = §e{getattr(game, key)}")
        return True

    @event_handler
    def on_player_quit(self, event: PlayerQuitEvent) -> None:
        self.mm.on_quit(event.player.name)
