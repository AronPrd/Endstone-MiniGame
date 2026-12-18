from endstone_minigame.theme import prefix as _ui_prefix

DEFAULT_MESSAGES = {
    "prefix": _ui_prefix("MiniGame"),
    "game_unknown": "§cJeu inconnu : {game}. Dispo : {list}.",
    "maintenance": "§cLe jeu {game} est en maintenance.",
    "already_in_game": "§cTu es déjà dans une file ou une partie.",
    "no_lobby_set": "§cLe lobby de {game} n'a pas encore de coordonnées.",
    "joined_queue": "§aTu rejoins la file {game}. En attente de joueurs...",
    "queue_full": "§cLa file de {game} est pleine ({max} joueurs max).",
    "left": "§7Tu as quitté la file / la partie.",
    "not_in_anything": "§cTu n'es dans aucune file ni partie.",
    "cannot_leave_in_game": "§cTu ne peux pas quitter une partie en cours. Déconnecte-toi pour abandonner.",
    "countdown": "§e{game} démarre dans {seconds}s...",
    "started": "§a{game} démarre !",
    "cancelled": "§cPas assez de joueurs, countdown annulé.",
    "no_arena": "§cAucune arène libre pour {game}, on attend.",
    "game_over": "§eLa partie {game} est terminée.",
    "player_only": "§cCommande réservée aux joueurs.",
    "no_permission": "§cPermission refusée.",
    "plugin_missing": "§cLe plugin mini-jeu '{plugin}' du jeu {game} est introuvable.",
    "created": "§aJeu {game} créé (plugin: {plugin}). Définis le lobby avec /mm setlobby {game}.",
    "deleted": "§aJeu {game} supprimé.",
    "lobby_set": "§aLobby de {game} défini à ta position.",
    "hub_set": "§aHub défini à ta position.",
    "maint_on": "§e{game} passé en maintenance.",
    "maint_off": "§a{game} sorti de maintenance.",
    "setting_set": "§a{game}.{key} = {value}",
    "invalid_number": "§cValeur invalide : {value}.",
    "reloaded": "§aConfiguration rechargée.",
    "bad_usage": "§cUsage : {usage}",
}

DEFAULT_CONFIG = {"messages": DEFAULT_MESSAGES, "hub": None, "games": {}}
