# Endstone-MiniGame

Configurable matchmaking plugin for Endstone servers.

## Installation

Drop `endstone_minigame-X.Y.Z-py3-none-any.whl` into the server's `plugins/` folder, then restart.

## Auto-update

The plugin checks the latest stable GitHub release:

- on startup;
- on server shutdown.

When a newer version is available, the wheel is downloaded to `plugins/`, the previous installation is removed and the new version is installed. Restart the server to apply it. Pre-releases and beta versions are ignored.

## Player experience

- Joining a queue sends a single chat message. Everything else is shown on the action bar.
- While the countdown runs, a thin progress bar empties above the hotbar: `Starting 13s  ||||||||||||||||||||`.
- The last 5 seconds play a `random.orb` sound with a rising pitch.
- When the game starts, `GO!` is shown on the action bar with a level-up sound.

All plugins share the same visual identity through `theme.py` (colors, symbols, progress bar and sound helpers). Chat replies carry no prefix: only the answer is shown.

## Commands

### Player

| Command | Description | Permission | Default |
|---|---|---|---|
| `/join <game>` | Join a mini-game queue | `matchmaking.command.join` | everyone |
| `/leave` | Leave the queue and return to the hub | `matchmaking.command.leave` | everyone |

A player in an ongoing game cannot use `/leave`: only disconnecting removes them from the match.

### Administration

All `/mm` subcommands are reserved for operators.

| Command | Description | Permission | Default |
|---|---|---|---|
| `/mm create <game> <plugin> [name]` | Create a mini-game linked to an arena plugin | `matchmaking.command.mm` + `matchmaking.admin` | OP |
| `/mm delete <game>` | Delete a mini-game | `matchmaking.command.mm` + `matchmaking.admin` | OP |
| `/mm setlobby <game>` | Set the lobby to your current position | `matchmaking.command.mm` + `matchmaking.admin` | OP |
| `/mm sethub` | Set the return hub | `matchmaking.command.mm` + `matchmaking.admin` | OP |
| `/mm maintenance <game> <on\|off>` | Toggle maintenance mode | `matchmaking.command.mm` + `matchmaking.admin` | OP |
| `/mm set <game> <key> <value>` | Change `min_players`, `max_players`, `countdown_seconds` or `display_name` | `matchmaking.command.mm` + `matchmaking.admin` | OP |
| `/mm start <game>` | Start a game manually | `matchmaking.command.mm` + `matchmaking.admin` | OP |
| `/mm stop <game>` | Stop the game and send players back to the hub | `matchmaking.command.mm` + `matchmaking.admin` | OP |
| `/mm list` | Show queues and arena status | `matchmaking.command.mm` + `matchmaking.admin` | OP |
| `/mm reload` | Reload the configuration | `matchmaking.command.mm` + `matchmaking.admin` | OP |

## Permissions

| Permission | Default | Usage |
|---|---|---|
| `matchmaking.command.join` | `true` | Allows `/join <game>` |
| `matchmaking.command.leave` | `true` | Allows `/leave` |
| `matchmaking.command.mm` | `op` | Allows access to the `/mm` command |
| `matchmaking.admin` | `op` | Allows running `/mm` subcommands |

To grant matchmaking administration to a non-OP group, give **both** permissions:

```text
/luckperms grant <group> permission matchmaking.command.mm
/luckperms grant <group> permission matchmaking.admin
```

`matchmaking.command.mm` opens the command and `matchmaking.admin` authorizes the actions. Without both, `/mm` stays denied.

## Configuration

Settings live in `plugins/minigame/config.json`. Chat messages are stored under the `messages` key and can be edited, then applied with `/mm reload`. On the first start after upgrading to v2, saved messages are reset to the new English defaults (tracked by `lang_version`).

## Arena plugin API

Matchmaking does not manage arenas itself: it queries the plugin linked to each game. That plugin must expose:

```python
def mm_list_arenas(self) -> list[dict]:
    return [{"id": "arena1", "free": True}, {"id": "arena2", "free": False}]

def mm_start_game(self, players: list[str], arena_id: str) -> bool:
    return True

def mm_remove_player(self, player: str) -> None:
    pass
```

`mm_remove_player` is optional and is called when a player disconnects.

### Setup example

```text
/mm sethub
/mm create bomberwar bomberwar
/mm setlobby bomberwar
/mm set bomberwar min_players 4
```

The second argument of `/mm create` must be the exact key of the plugin loaded by Endstone, not the GitHub repository name. For Quake the command is:

```text
/mm create quake quake
```

Players then join with `/join bomberwar` or `/join quake`.

## Release

Pushing to `main` triggers the build and publishes the wheel through GitHub Actions.
