import json
import os
from dataclasses import dataclass, field
from typing import Optional

from endstone.command import Command

from endstone_minigame.config import DEFAULT_CONFIG, DEFAULT_MESSAGES
from endstone_minigame import theme

LANG_VERSION = 2


@dataclass
class Game:
    id: str
    display_name: str
    plugin_name: str
    min_players: int = 2
    max_players: int = 16
    countdown_seconds: int = 30
    maintenance: bool = False
    lobby_coords: Optional[tuple] = None
    lobby_world: str = "world"
    start_commands: list = field(default_factory=list)
    end_commands: list = field(default_factory=list)
    queue: set = field(default_factory=set)
    playing: set = field(default_factory=set)
    state: str = "WAITING"
    countdown: Optional[int] = None


class MatchmakingManager:
    def __init__(self, plugin):
        self.plugin = plugin
        self.server = plugin.server
        self.games: dict[str, Game] = {}
        self.config_path = os.path.join(plugin.data_folder, "config.json")
        self.raw = {}
        self.reload_config()
        self._load_games()
        if self._migrated:
            self.save_config()

    def reload_config(self):
        os.makedirs(self.plugin.data_folder, exist_ok=True)
        if not os.path.exists(self.config_path):
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(DEFAULT_CONFIG, f, indent=2, ensure_ascii=False)
        with open(self.config_path, "r", encoding="utf-8") as f:
            self.raw = json.load(f)
        self.raw.setdefault("messages", {})
        self._migrated = False
        if self.raw.get("lang_version") != LANG_VERSION:
            self.raw["messages"] = dict(DEFAULT_MESSAGES)
            self.raw["lang_version"] = LANG_VERSION
            self._migrated = True
        for k, v in DEFAULT_MESSAGES.items():
            self.raw["messages"].setdefault(k, v)
        self.raw["messages"]["prefix"] = ""
        self.raw.setdefault("hub", None)
        self.raw.setdefault("games", {})

    def save_config(self):
        data = {
            "lang_version": LANG_VERSION,
            "messages": self.raw["messages"],
            "hub": self.raw.get("hub"),
            "games": {},
        }
        for gid, g in self.games.items():
            data["games"][gid] = {
                "display_name": g.display_name,
                "plugin_name": g.plugin_name,
                "min_players": g.min_players,
                "max_players": g.max_players,
                "countdown_seconds": g.countdown_seconds,
                "maintenance": g.maintenance,
                "lobby_coords": list(g.lobby_coords) if g.lobby_coords else None,
                "lobby_world": g.lobby_world,
                "start_commands": g.start_commands,
                "end_commands": g.end_commands,
            }
        self.raw["games"] = data["games"]
        with open(self.config_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def _load_games(self):
        for gid, d in self.raw.get("games", {}).items():
            self.games[gid] = Game(
                id=gid,
                display_name=d.get("display_name", gid.capitalize()),
                plugin_name=d.get("plugin_name", ""),
                min_players=d.get("min_players", 2),
                max_players=d.get("max_players", 16),
                countdown_seconds=d.get("countdown_seconds", 30),
                maintenance=d.get("maintenance", False),
                lobby_coords=tuple(d["lobby_coords"]) if d.get("lobby_coords") else None,
                lobby_world=d.get("lobby_world", "world"),
                start_commands=d.get("start_commands", []),
                end_commands=d.get("end_commands", []),
            )

    def msg(self, key: str, **kw) -> str:
        text = self.raw["messages"].get(key, key)
        return text.format(**kw) if kw else text

    def console(self, cmd: str):
        try:
            sender = getattr(self.server, "command_sender", None)
            if sender is None:
                return
            self.server.dispatch_command(sender, cmd)
        except Exception:
            pass

    def tell(self, sender, text: str):
        try:
            sender.send_message(text)
        except Exception:
            pass

    def tell_name(self, name: str, text: str):
        try:
            player = self.server.get_player(name)
            if player:
                player.send_message(text)
        except Exception:
            pass

    def teleport(self, player: str, coords: tuple, world: str):
        x, y, z = coords
        self.console(f"execute in {world} run tp {player} {x} {y} {z}")

    def send_to_hub(self, player: str):
        hub = self.raw.get("hub")
        if hub and hub.get("coords"):
            self.teleport(player, tuple(hub["coords"]), hub.get("world", "world"))

    def get_minigame(self, g: Game):
        try:
            return self.server.plugin_manager.get_plugin(g.plugin_name)
        except Exception:
            return None

    def find_game_of_player(self, player: str) -> Optional[Game]:
        for g in self.games.values():
            if player in g.queue or player in g.playing:
                return g
        return None

    def _has_free_arena(self, g: Game) -> bool:
        mg = self.get_minigame(g)
        if mg is None:
            return False
        try:
            arenas = mg.mm_list_arenas() or []
            return any(a.get("free") for a in arenas)
        except Exception:
            return False

    def handle_join(self, sender, game_id: str) -> bool:
        g = self.games.get(game_id)
        if not g:
            self.tell(sender, self.msg("prefix") + self.msg("game_unknown", game=game_id, list=", ".join(self.games) or "none"))
            return True
        if g.maintenance:
            self.tell(sender, self.msg("prefix") + self.msg("maintenance", game=g.display_name))
            return True
        if self.find_game_of_player(sender.name):
            self.tell(sender, self.msg("prefix") + self.msg("already_in_game"))
            return True
        if not g.lobby_coords:
            self.tell(sender, self.msg("prefix") + self.msg("no_lobby_set", game=g.display_name))
            return True
        if len(g.queue) >= g.max_players:
            self.tell(sender, self.msg("prefix") + self.msg("queue_full", game=g.display_name, max=g.max_players))
            return True
        if self.get_minigame(g) is None:
            self.tell(sender, self.msg("prefix") + self.msg("plugin_missing", plugin=g.plugin_name, game=g.display_name))
            return True

        g.queue.add(sender.name)
        self.teleport(sender.name, g.lobby_coords, g.lobby_world)
        self.tell(sender, self.msg("prefix") + self.msg("joined_queue", game=g.display_name))
        self.check_start(g)
        return True

    def handle_leave(self, sender) -> bool:
        g = self.find_game_of_player(sender.name)
        if not g:
            self.tell(sender, self.msg("prefix") + self.msg("not_in_anything"))
            return True

        if sender.name in g.playing:
            self.tell(sender, self.msg("prefix") + self.msg("cannot_leave_in_game"))
            return True

        if sender.name in g.queue:
            g.queue.discard(sender.name)

        self.send_to_hub(sender.name)
        self.tell(sender, self.msg("prefix") + self.msg("left"))
        self.check_cancel(g)
        return True

    def check_start(self, g: Game):
        if g.state != "WAITING" or len(g.queue) < g.min_players:
            return
        g.state = "COUNTDOWN"
        g.countdown = g.countdown_seconds
        self._tick(g)

    def _render_countdown(self, g: Game, name: str):
        player = self.server.get_player(name)
        if player is None:
            return
        total = g.countdown_seconds or 1
        remaining = g.countdown if g.countdown is not None else 0
        pbar = theme.bar(remaining, total, length=20)
        text = f"{theme.AQUA}Starting {theme.YELLOW}{remaining}s  {pbar}"
        theme.actionbar(player, text)
        if 1 <= remaining <= 5:
            theme.sound(
                self.server, name, "random.orb",
                volume=1.0, pitch=1.0 + (5 - remaining) * 0.1,
            )

    def _tick(self, g: Game):
        if g.state != "COUNTDOWN" or g.countdown is None:
            return
        if len(g.queue) < g.min_players:
            g.state = "WAITING"
            g.countdown = None
            for p in list(g.queue):
                player = self.server.get_player(p)
                if player is not None:
                    theme.actionbar(player, f"{theme.RED}{theme.CROSS} {theme.GRAY}Countdown cancelled, waiting for players...")
            return
        if g.countdown <= 0:
            self._start_game(g)
            return
        for p in list(g.queue):
            self._render_countdown(g, p)
        g.countdown -= 1
        self.server.scheduler.run_task(self.plugin, lambda: self._tick(g), delay=20)

    def _start_game(self, g: Game):
        mg = self.get_minigame(g)
        if mg is None:
            g.state = "WAITING"
            g.countdown = None
            for p in list(g.queue):
                self.tell_name(p, self.msg("prefix") + self.msg("plugin_missing", plugin=g.plugin_name, game=g.display_name))
            return

        free_arena = None
        try:
            arenas = mg.mm_list_arenas() or []
            free_arena = next((a for a in arenas if a.get("free")), None)
        except Exception:
            free_arena = None
        if free_arena is None:
            g.state = "WAITING"
            g.countdown = None
            for p in list(g.queue):
                self.tell_name(p, self.msg("prefix") + self.msg("no_arena", game=g.display_name))
            return

        players = list(g.queue)[: g.max_players]
        g.queue.clear()
        arena_id = free_arena.get("id")
        try:
            ok = mg.mm_start_game(players, arena_id)
        except Exception:
            ok = False

        if ok is False:
            g.queue.update(players)
            g.state = "WAITING"
            g.countdown = None
            for p in players:
                self.tell_name(p, self.msg("prefix") + self.msg("no_arena", game=g.display_name))
            return

        g.playing = set(players)
        g.state = "PLAYING"
        g.countdown = None
        for p in players:
            player = self.server.get_player(p)
            if player is not None:
                theme.actionbar(player, f"{theme.GREEN}{theme.BOLD}GO ! {theme.GRAY}- {theme.WHITE}{g.display_name}")
                theme.sound(self.server, p, "random.levelup", volume=1.0, pitch=1.2)
        for cmd in g.start_commands:
            self.console(cmd.format(game=g.id, arena=arena_id, players=len(players)))

    def check_cancel(self, g: Game):
        if g.state == "COUNTDOWN" and len(g.queue) < g.min_players:
            g.state = "WAITING"
            g.countdown = None

    def monitor(self):
        for g in list(self.games.values()):
            if g.state == "PLAYING" and not g.playing:
                g.state = "WAITING"
                g.countdown = None
                for cmd in g.end_commands:
                    self.console(cmd.format(game=g.id))
                continue
            if g.state != "WAITING" or len(g.queue) < g.min_players:
                continue
            if self._has_free_arena(g):
                self.check_start(g)

    def on_command(self, sender, command: Command, args: list) -> bool:
        name = command.name.lower()
        if name == "leave":
            return self.handle_leave(sender) if self._is_player(sender) else True
        if name == "join":
            if not self._is_player(sender) or not args:
                self.tell(sender, self.msg("bad_usage", usage="/join <game>"))
                return True
            return self.handle_join(sender, args[0].lower())
        if name == "mm":
            return self._handle_mm(sender, args)
        return False

    def _is_player(self, sender) -> bool:
        return hasattr(sender, "name")

    def _handle_mm(self, sender, args: list) -> bool:
        if not self._has_admin(sender):
            self.tell(sender, self.msg("no_permission"))
            return True
        usage = "/mm create|delete|setlobby|sethub|maintenance|set|setmin|setmax|setcountdown|start|stop|list|reload"
        if not args:
            self.tell(sender, self.msg("bad_usage", usage=usage))
            return True

        sub = args[0].lower()
        if sub == "list":
            self._cmd_list(sender)
            return True
        if sub == "reload":
            self.reload_config()
            self.games.clear()
            self._load_games()
            if self._migrated:
                self.save_config()
            self.tell(sender, self.msg("prefix") + self.msg("reloaded"))
            return True
        if sub == "sethub":
            if not self._is_player(sender):
                self.tell(sender, self.msg("player_only"))
                return True
            loc = self._player_loc(sender)
            if loc:
                self.raw["hub"] = {"coords": [loc[0], loc[1], loc[2]], "world": loc[3]}
                self.save_config()
                self.tell(sender, self.msg("prefix") + self.msg("hub_set"))
            return True
        if sub == "create" and len(args) >= 2:
            self._cmd_create(sender, args)
            return True
        if sub == "delete" and len(args) >= 2:
            gid = args[1].lower()
            if gid in self.games:
                del self.games[gid]
                self.save_config()
                self.tell(sender, self.msg("prefix") + self.msg("deleted", game=gid))
            return True
        if sub == "setlobby" and len(args) >= 2:
            self._cmd_setlobby(sender, args[1].lower())
            return True
        if sub == "maintenance" and len(args) >= 3:
            g = self.games.get(args[1].lower())
            if g:
                g.maintenance = args[2].lower() in ("on", "true", "1", "yes")
                self.save_config()
                key = "maint_on" if g.maintenance else "maint_off"
                self.tell(sender, self.msg("prefix") + self.msg(key, game=g.display_name))
            return True
        if sub in ("setmin", "setmax", "setcountdown") and len(args) >= 3:
            self._cmd_setting(sender, sub, args[1].lower(), args[2])
            return True
        if sub == "set" and len(args) >= 4:
            g = self.games.get(args[1].lower())
            if g and hasattr(g, args[2]):
                setattr(g, args[2], self._coerce(args[3]))
                self.save_config()
                self.tell(sender, f"§a{g.id}.{args[2]} = {getattr(g, args[2])}")
            return True
        if sub in ("start", "stop") and len(args) >= 2:
            self._cmd_force(sender, args[1].lower(), sub)
            return True

        self.tell(sender, self.msg("bad_usage", usage=usage))
        return True

    def _cmd_setting(self, sender, sub: str, gid: str, raw_value: str):
        g = self.games.get(gid)
        if not g:
            self.tell(sender, self.msg("prefix") + self.msg("game_unknown", game=gid, list=", ".join(self.games)))
            return
        try:
            value = int(raw_value)
        except ValueError:
            self.tell(sender, self.msg("prefix") + self.msg("invalid_number", value=raw_value))
            return

        if sub == "setmin":
            if value < 1:
                value = 1
            g.min_players = value
            if g.max_players < g.min_players:
                g.max_players = g.min_players
            key, final = "min_players", g.min_players
        elif sub == "setmax":
            if value < 1:
                value = 1
            g.max_players = value
            if g.min_players > g.max_players:
                g.min_players = g.max_players
            key, final = "max_players", g.max_players
        else:
            if value < 0:
                value = 0
            g.countdown_seconds = value
            key, final = "countdown_seconds", g.countdown_seconds

        self.save_config()
        self.tell(sender, self.msg("prefix") + self.msg("setting_set", game=gid, key=key, value=final))

    def _cmd_create(self, sender, args: list):
        gid = args[1].lower()
        if gid in self.games:
            self.tell(sender, f"§cGame {gid} already exists.")
            return
        if len(args) < 3:
            self.tell(sender, self.msg("bad_usage", usage=f"/mm create {gid} <minigame_plugin_name>"))
            return
        plugin_name = args[2]
        display = args[3] if len(args) >= 4 else gid.capitalize()
        self.games[gid] = Game(id=gid, display_name=display, plugin_name=plugin_name)
        self.save_config()
        self.tell(sender, self.msg("prefix") + self.msg("created", game=gid, plugin=plugin_name))
        self.tell(sender, f"§7The plugin must expose mm_list_arenas() and mm_start_game(). Then run /mm setlobby {gid}.")

    def _cmd_setlobby(self, sender, gid: str):
        g = self.games.get(gid)
        if not g:
            self.tell(sender, self.msg("game_unknown", game=gid, list=", ".join(self.games)))
            return
        if not self._is_player(sender):
            self.tell(sender, self.msg("player_only"))
            return
        loc = self._player_loc(sender)
        if not loc:
            self.tell(sender, "§cPosition not found.")
            return
        g.lobby_coords = (loc[0], loc[1], loc[2])
        g.lobby_world = loc[3]
        self.save_config()
        self.tell(sender, self.msg("prefix") + self.msg("lobby_set", game=gid))

    def _cmd_force(self, sender, gid: str, action: str):
        g = self.games.get(gid)
        if not g:
            self.tell(sender, self.msg("game_unknown", game=gid, list=", ".join(self.games)))
            return
        if action == "start":
            if g.queue:
                self._start_game(g)
                self.tell(sender, f"§aGame {gid} started manually.")
            else:
                self.tell(sender, "§cNo players in the queue.")
        else:
            for p in list(g.playing):
                self.send_to_hub(p)
            g.playing.clear()
            g.state = "WAITING"
            g.countdown = None
            for cmd in g.end_commands:
                self.console(cmd.format(game=g.id))
            self.tell(sender, f"§a{gid} stopped.")

    def _cmd_list(self, sender):
        self.tell(sender, "§8§l--- Mini-games ---")
        if not self.games:
            self.tell(sender, "§7No games yet. Create one: /mm create <id> <plugin>")
            return
        for gid, g in self.games.items():
            flag = " §c[MAINT]" if g.maintenance else ""
            arenas_txt = "?"
            mg = self.get_minigame(g)
            if mg is not None:
                try:
                    arenas = mg.mm_list_arenas() or []
                    free = sum(1 for a in arenas if a.get("free"))
                    arenas_txt = f"{free}/{len(arenas)} free"
                except Exception:
                    arenas_txt = "API error"
            self.tell(sender, f"§b{g.display_name} §7({gid})§r{flag} §8- queue: {len(g.queue)}/{g.max_players} | min: {g.min_players} | countdown: {g.countdown_seconds}s | arenas: {arenas_txt} | state: {g.state}")

    def _has_admin(self, sender) -> bool:
        if hasattr(sender, "has_permission"):
            try:
                if sender.has_permission("matchmaking.admin"):
                    return True
            except Exception:
                pass
        return bool(getattr(sender, "is_op", False))

    def _player_loc(self, sender):
        try:
            loc = sender.location
            world = "world"
            try:
                world = loc.dimension.name
            except Exception:
                pass
            return (round(loc.x, 1), round(loc.y, 1), round(loc.z, 1), world)
        except Exception:
            return None

    def _coerce(self, value: str):
        low = value.lower()
        if low in ("true", "false"):
            return low == "true"
        try:
            return int(value)
        except ValueError:
            return value

    def on_quit(self, player_name: str):
        for g in self.games.values():
            g.queue.discard(player_name)
            if player_name in g.playing:
                g.playing.discard(player_name)
                mg = self.get_minigame(g)
                if mg is not None and hasattr(mg, "mm_remove_player"):
                    try:
                        mg.mm_remove_player(player_name)
                    except Exception:
                        pass
