# Endstone-MiniGame

Plugin de matchmaking configurable pour serveur Endstone. Il crée et gère des mini-jeux entièrement en jeu, sans toucher au code, et délègue la gestion des arènes à des plugins mini-jeux externes via une API simple.

## Fonctionnement

Un mini-jeu est créé avec une commande, relié à un plugin d'arènes, et possède un lobby unique où les joueurs attendent. Quand le nombre minimum de joueurs est atteint, un countdown démarre puis le matchmaking demande au plugin mini-jeu une arène libre et y envoie les joueurs. Le matchmaking ne gère aucune arène : il interroge le plugin pour connaître leur état.

## Commandes joueur

| Commande | Description |
| --- | --- |
| `/join <jeu>` | Rejoindre la file d'un mini-jeu. |
| `/leave` | Quitter la file ou la partie en cours (commune à tous les jeux, renvoie au hub). |

## Commandes administration

Permission requise : `matchmaking.admin`.

| Commande | Description |
| --- | --- |
| `/mm create <jeu> <plugin> [nom]` | Crée un jeu lié au plugin d'arènes, avec un lobby par défaut. |
| `/mm delete <jeu>` | Supprime un jeu. |
| `/mm setlobby <jeu>` | Définit les coordonnées du lobby à ta position. |
| `/mm sethub` | Définit le hub global (retour sur `/leave` et fin de partie). |
| `/mm maintenance <jeu> <on\|off>` | Active ou désactive la maintenance (bloque les joins). |
| `/mm set <jeu> <clé> <valeur>` | Modifie un paramètre (min_players, max_players, countdown_seconds, display_name...). |
| `/mm start <jeu>` | Lance une partie manuellement. |
| `/mm stop <jeu>` | Arrête la partie et renvoie les joueurs au hub. |
| `/mm list` | Affiche l'état des jeux et des arènes (interrogées auprès des plugins). |
| `/mm reload` | Recharge la configuration. |

## Contrat d'API des plugins mini-jeux

Le plugin d'arènes lié à un jeu doit exposer ces méthodes :

```python
def mm_list_arenas(self) -> list[dict]:
    # Retourne l'état des arènes
    return [{"id": "arena1", "free": True}, {"id": "arena2", "free": False}]

def mm_start_game(self, players: list[str], arena_id: str) -> bool:
    # Démarre une partie sur l'arène donnée, retourne True si OK
    return True

def mm_remove_player(self, player: str) -> None:
    # Optionnel : retire un joueur (leave ou déconnexion)
    pass
```

## Exemple de mise en place

```
/mm sethub
/mm create bomberwar BomberWarPlugin
/mm setlobby bomberwar
/mm set bomberwar min_players 4
```

Les joueurs font ensuite `/join bomberwar`.

## Installation et mise à jour

Le plugin dispose d'une mise à jour automatique : au démarrage, il compare sa version à la dernière release GitHub et télécharge le nouveau wheel si nécessaire (un redémarrage du serveur applique la mise à jour).
