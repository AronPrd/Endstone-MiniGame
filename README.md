# Endstone-MiniGame

Plugin de matchmaking configurable pour serveur Endstone.

## Installation

Placez le fichier `endstone_minigame-X.Y.Z-py3-none-any.whl` dans le dossier `plugins/` du serveur, puis redémarrez.

## Auto-update

Le plugin vérifie la dernière release stable GitHub :

- au démarrage ;
- à l'arrêt du serveur ;

Lorsqu'une version plus récente est disponible, le wheel est téléchargé dans `plugins/`, l'ancienne installation est supprimée, puis la nouvelle version est appliquée au redémarrage suivant. Les préreleases et versions bêta sont ignorées.

## Commandes

### Joueur

| Commande | Description | Permission | Défaut |
|---|---|---|---|
| `/join <jeu>` | Rejoint la file d'un mini-jeu | `matchmaking.command.join` | tout le monde |
| `/leave` | Quitte la file d'attente et renvoie au hub | `matchmaking.command.leave` | tout le monde |

Un joueur en pleine partie ne peut pas utiliser `/leave` : seule la déconnexion le retire du match.

### Administration

Toutes les sous-commandes `/mm` sont réservées aux opérateurs.

| Commande | Description | Permission | Défaut |
|---|---|---|---|
| `/mm create <jeu> <plugin> [nom]` | Crée un mini-jeu lié à un plugin d'arènes | `matchmaking.command.mm` + `matchmaking.admin` | OP |
| `/mm delete <jeu>` | Supprime un mini-jeu | `matchmaking.command.mm` + `matchmaking.admin` | OP |
| `/mm setlobby <jeu>` | Définit le lobby à la position actuelle | `matchmaking.command.mm` + `matchmaking.admin` | OP |
| `/mm sethub` | Définit le hub de retour | `matchmaking.command.mm` + `matchmaking.admin` | OP |
| `/mm maintenance <jeu> <on\|off>` | Active ou désactive la maintenance | `matchmaking.command.mm` + `matchmaking.admin` | OP |
| `/mm set <jeu> <clé> <valeur>` | Modifie `min_players`, `max_players`, `countdown_seconds` ou `display_name` | `matchmaking.command.mm` + `matchmaking.admin` | OP |
| `/mm start <jeu>` | Lance une partie manuellement | `matchmaking.command.mm` + `matchmaking.admin` | OP |
| `/mm stop <jeu>` | Arrête la partie et renvoie les joueurs au hub | `matchmaking.command.mm` + `matchmaking.admin` | OP |
| `/mm list` | Affiche la file et l'état des arènes | `matchmaking.command.mm` + `matchmaking.admin` | OP |
| `/mm reload` | Recharge la configuration | `matchmaking.command.mm` + `matchmaking.admin` | OP |

## Permissions

| Permission | Défaut | Usage |
|---|---|---|
| `matchmaking.command.join` | `true` | Autorise `/join <jeu>` |
| `matchmaking.command.leave` | `true` | Autorise `/leave` |
| `matchmaking.command.mm` | `op` | Autorise l'accès à la commande `/mm` |
| `matchmaking.admin` | `op` | Autorise l'exécution des sous-commandes `/mm` |

Pour donner l'administration du matchmaking à un grade non-op, il faut accorder **les deux** permissions :

```text
/luckperms grant <groupe> permission matchmaking.command.mm
/luckperms grant <groupe> permission matchmaking.admin
```

`matchmaking.command.mm` ouvre la commande, `matchmaking.admin` autorise réellement les actions. Sans les deux, `/mm` reste refusé.

### API des plugins d'arènes

Le matchmaking ne gère aucune arène : il interroge le plugin lié à chaque jeu. Ce plugin doit exposer :

```python
def mm_list_arenas(self) -> list[dict]:
    return [{"id": "arena1", "free": True}, {"id": "arena2", "free": False}]

def mm_start_game(self, players: list[str], arena_id: str) -> bool:
    return True

def mm_remove_player(self, player: str) -> None:
    pass
```

`mm_remove_player` est optionnel et appelé lors d'une déconnexion.

### Exemple de mise en place

```text
/mm sethub
/mm create bomberwar bomberwar
/mm setlobby bomberwar
/mm set bomberwar min_players 4
```

Le deuxième argument de `/mm create` doit être la clé exacte du plugin chargé par Endstone, pas le nom du dépôt GitHub. Pour Quake, la commande est :

```text
/mm create quake quake
```

Les joueurs rejoignent ensuite avec `/join bomberwar` ou `/join quake`.

## Release

Pousser un tag `vX.Y.Z` déclenche le build et la publication du wheel via GitHub Actions.
