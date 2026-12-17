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

| Commande | Description |
|---|---|
| `/join <jeu>` | Rejoint la file d'un mini-jeu |
| `/leave` | Quitte la file d'attente et renvoie au hub |

Un joueur en pleine partie ne peut pas utiliser `/leave` : seule la déconnexion le retire du match. Permission : `matchmaking.command.join`, `matchmaking.command.leave`.

### Administration

Permission : `matchmaking.admin` (opérateurs).

| Commande | Description |
|---|---|
| `/mm create <jeu> <plugin> [nom]` | Crée un mini-jeu lié à un plugin d'arènes, avec un lobby par défaut |
| `/mm delete <jeu>` | Supprime un mini-jeu |
| `/mm setlobby <jeu>` | Définit les coordonnées du lobby à la position actuelle |
| `/mm sethub` | Définit le hub où sont renvoyés les joueurs |
| `/mm maintenance <jeu> <on\|off>` | Active ou désactive la maintenance (bloque les joins) |
| `/mm set <jeu> <clé> <valeur>` | Modifie un paramètre : `min_players`, `max_players`, `countdown_seconds`, `display_name` |
| `/mm start <jeu>` | Lance une partie manuellement |
| `/mm stop <jeu>` | Arrête la partie et renvoie les joueurs au hub |
| `/mm list` | Affiche la file et l'état des arènes de chaque jeu |
| `/mm reload` | Recharge la configuration |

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

```
/mm sethub
/mm create bomberwar BomberWarPlugin
/mm setlobby bomberwar
/mm set bomberwar min_players 4
```

Les joueurs rejoignent ensuite avec `/join bomberwar`.

## Release

Pousser un tag `vX.Y.Z` déclenche le build et la publication du wheel via GitHub Actions.
