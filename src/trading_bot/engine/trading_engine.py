import logging
import time
from dataclasses import dataclass

from trading_bot.config.settings import Settings
from trading_bot.domain.interfaces import Broker, Strategy
from trading_bot.domain.models import OrderRequest, Position

logger = logging.getLogger(__name__)


@dataclass
class TradingEngine:
    """
    Boucle principale : récupère les bougies, évalue la stratégie,
    exécute les ordres via le broker.
    """

    broker: Broker
    strategy: Strategy
    settings: Settings

    def run_once(self) -> None:
        candles = self.broker.fetch_candles(
            epic=self.settings.epic,
            resolution=self.settings.resolution,
            count=self.settings.candle_count,
        )
        signal = self.strategy.evaluate(candles)
        positions = self.broker.get_open_positions(epic=self.settings.epic)

        if positions:
            logger.debug(
                "Position ouverte (%s) — attente TP/SL ou signal opposé",
                positions[0].direction.value,
            )
            if signal and self._should_reverse(positions[0], signal.direction):
                logger.info("Signal opposé détecté — fermeture avant renversement")
                self.broker.close_position(positions[0])
                self._open_from_signal(signal)
            return

        if signal:
            self._open_from_signal(signal)
        else:
            logger.debug("Aucun signal — pas d'action")

    def run_forever(self) -> None:
        logger.info(
            "Démarrage bot | epic=%s | stratégie=%s | résolution=%s",
            self.settings.epic,
            self.strategy.name,
            self.settings.resolution,
        )
        self.broker.connect()
        try:
            while True:
                try:
                    self.run_once()
                except Exception:
                    logger.exception("Erreur durant le cycle de trading")
                time.sleep(self.settings.poll_interval_seconds)
        finally:
            self.broker.disconnect()

    def _open_from_signal(self, signal) -> None:
        logger.info(
            "Signal %s | prix=%.2f | MM rapide=%.2f | MM lente=%.2f | %s",
            signal.direction.value,
            signal.price,
            signal.fast_ma,
            signal.slow_ma,
            signal.reason,
        )
        request = OrderRequest(
            epic=self.settings.epic,
            direction=signal.direction,
            size=self.settings.position_size,
            stop_loss_points=self.settings.stop_loss_points,
            take_profit_points=self.settings.take_profit_points,
            currency_code=self.settings.currency_code,
        )
        self.broker.open_position(request)

    @staticmethod
    def _should_reverse(position: Position, new_direction) -> bool:
        return position.direction != new_direction
