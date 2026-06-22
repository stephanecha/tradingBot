import logging
from datetime import datetime

import pandas as pd
from trading_ig.rest import IGService

from trading_bot.brokers.ig_session import connect_ig_service
from trading_bot.data.resolution import normalize_resolution
from trading_bot.domain.interfaces import Broker
from trading_bot.domain.models import Candle, Direction, OrderRequest, Position

logger = logging.getLogger(__name__)


class IGMarketsBroker(Broker):
    """Adaptateur IG Markets via la librairie trading-ig."""

    def __init__(
        self,
        username: str,
        password: str,
        api_key: str,
        account_type: str = "DEMO",
        account_number: str | None = None,
        session_version: str = "3",
    ) -> None:
        self._username = username
        self._password = password
        self._api_key = api_key
        self._account_type = account_type
        self._account_number = account_number
        self._session_version = session_version
        self._service: IGService | None = None

    def connect(self) -> None:
        self._service = IGService(
            self._username,
            self._password,
            self._api_key,
            self._account_type,
            acc_number=self._account_number,
        )
        used_version = connect_ig_service(
            self._service,
            account_number=self._account_number,
            session_version=self._session_version,
        )
        logger.info(
            "Session IG ouverte (%s, v%s, compte=%s)",
            self._account_type,
            used_version,
            self._account_number or "defaut",
        )

    def disconnect(self) -> None:
        if self._service is not None:
            self._service.logout()
            self._service = None
            logger.info("Session IG fermée")

    @property
    def service(self) -> IGService:
        if self._service is None:
            raise RuntimeError("Broker non connecté. Appelez connect() d'abord.")
        return self._service

    def fetch_candles(self, epic: str, resolution: str, count: int) -> list[Candle]:
        resolution = normalize_resolution(resolution)
        response = self.service.fetch_historical_prices_by_epic_and_num_points(
            epic=epic,
            resolution=resolution,
            numpoints=count,
        )
        prices = response["prices"]
        return self._prices_to_candles(prices)

    def get_open_positions(self, epic: str | None = None) -> list[Position]:
        df = self.service.fetch_open_positions()
        if df is None or df.empty:
            return []

        positions: list[Position] = []
        for _, row in df.iterrows():
            row_epic = str(row["epic"])
            if epic is not None and row_epic != epic:
                continue

            direction = Direction.LONG if row["direction"] == "BUY" else Direction.SHORT
            positions.append(
                Position(
                    deal_id=str(row["dealId"]),
                    epic=row_epic,
                    direction=direction,
                    size=float(row["size"]),
                    open_level=float(row["level"]),
                    stop_level=_optional_float(row.get("stopLevel")),
                    limit_level=_optional_float(row.get("limitLevel")),
                )
            )
        return positions

    def open_position(self, request: OrderRequest) -> Position:
        response = self.service.create_open_position(
            currency_code=request.currency_code,
            direction=request.direction.value,
            epic=request.epic,
            order_type="MARKET",
            expiry="-",
            force_open="true",
            guaranteed_stop="false",
            size=request.size,
            level=None,
            limit_distance=request.take_profit_points,
            limit_level=None,
            quote_id=None,
            stop_distance=request.stop_loss_points,
            stop_level=None,
            trailing_stop=None,
            trailing_stop_increment=None,
        )

        deal_ref = response.get("dealReference")
        if not deal_ref:
            raise RuntimeError(f"Ordre rejeté par IG : {response}")

        confirmation = self.service.fetch_deal_by_deal_reference(deal_ref)
        reason = confirmation.get("reason", "")
        if reason and reason != "SUCCESS":
            raise RuntimeError(f"Ordre non confirmé : {confirmation}")

        direction = (
            Direction.LONG if confirmation["direction"] == "BUY" else Direction.SHORT
        )
        position = Position(
            deal_id=str(confirmation["dealId"]),
            epic=request.epic,
            direction=direction,
            size=float(confirmation["size"]),
            open_level=float(confirmation["level"]),
            stop_level=_optional_float(confirmation.get("stopLevel")),
            limit_level=_optional_float(confirmation.get("limitLevel")),
        )
        logger.info(
            "Position ouverte : %s %s @ %.2f (TP=%.1f pts, SL=%.1f pts)",
            position.direction.value,
            position.epic,
            position.open_level,
            request.take_profit_points,
            request.stop_loss_points,
        )
        return position

    def close_position(self, position: Position) -> None:
        self.service.close_open_position(
            deal_id=position.deal_id,
            direction=position.direction.opposite.value,
            epic=position.epic,
            expiry="-",
            level=None,
            order_type="MARKET",
            quote_id=None,
            size=position.size,
        )
        logger.info("Position fermée : deal_id=%s", position.deal_id)

    @staticmethod
    def _prices_to_candles(prices: pd.DataFrame) -> list[Candle]:
        candles: list[Candle] = []
        for timestamp, row in prices.iterrows():
            bid = row["bid"]
            ask = row["ask"]
            candles.append(
                Candle(
                    timestamp=_to_datetime(timestamp),
                    open=(float(bid["Open"]) + float(ask["Open"])) / 2,
                    high=(float(bid["High"]) + float(ask["High"])) / 2,
                    low=(float(bid["Low"]) + float(ask["Low"])) / 2,
                    close=(float(bid["Close"]) + float(ask["Close"])) / 2,
                )
            )
        return candles


def _optional_float(value) -> float | None:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    return float(value)


def _to_datetime(value) -> datetime:
    if isinstance(value, datetime):
        return value
    return pd.Timestamp(value).to_pydatetime()
