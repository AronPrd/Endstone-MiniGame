from endstone.plugin import Plugin

from endstone_minigame.updater import run_auto_update

__version__ = "0.2.0"


class MiniGamePlugin(Plugin):
    prefix = "MiniGame"
    api_version = "0.11"

    def on_load(self) -> None:
        run_auto_update()

    def on_enable(self) -> None:
        self.logger.info("Endstone-MiniGame active (v%s)", __version__)

    def on_disable(self) -> None:
        run_auto_update()
        self.logger.info("Endstone-MiniGame desactive")
