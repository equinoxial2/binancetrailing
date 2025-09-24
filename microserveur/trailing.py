"""Custom trailing-stop management built on top of the Binance client."""

from __future__ import annotations

import logging
import threading
import time
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Any, Callable, Optional

from microserveur._command_parser import ParsedOrder


LOGGER = logging.getLogger(__name__)


class TrailingStopError(Exception):
    """Raised when the trailing-stop engine cannot proceed."""


@dataclass
class TrailingStopConfig:
    side: str
    symbol: str
    quantity: str
    callback_ratio: Decimal
    activation_price: Optional[Decimal]


def run_trailing_loop(
    config: TrailingStopConfig,
    get_price: Callable[[], Decimal],
    place_market_order: Callable[[], Any],
    sleep_fn: Callable[[float], None],
    poll_interval: float,
    logger: logging.Logger,
) -> None:
    """Track price evolution and fire a market order once the trailing stop is hit."""
    if config.side != "SELL":
        raise TrailingStopError("Le trailing stop personnalisé est uniquement disponible pour les ventes.")

    if config.callback_ratio <= 0:
        raise TrailingStopError("Le callback doit être strictement positif.")

    activated = config.activation_price is None
    highest_price: Optional[Decimal] = None

    while True:
        try:
            price = get_price()
        except Exception as exc:  # pragma: no cover - network/API failures
            logger.warning("Impossible de récupérer le prix pour %s: %s", config.symbol, exc)
            sleep_fn(poll_interval)
            continue

        if price <= 0:
            logger.warning("Prix invalide reçu pour %s: %s", config.symbol, price)
            sleep_fn(poll_interval)
            continue

        if not activated:
            activation = config.activation_price
            if activation is not None and price >= activation:
                activated = True
                highest_price = price
                logger.info(
                    "Trailing stop activé pour %s à %.8f avec callback %.4f",
                    config.symbol,
                    price,
                    config.callback_ratio,
                )
            sleep_fn(poll_interval)
            continue

        if highest_price is None or price > highest_price:
            highest_price = price
            sleep_fn(poll_interval)
            continue

        threshold = highest_price * (Decimal("1") - config.callback_ratio)
        if price <= threshold:
            logger.info(
                "Prix %s a atteint %.8f, déclenchement du trailing stop (seuil %.8f)",
                config.symbol,
                price,
                threshold,
            )
            place_market_order()
            break

        sleep_fn(poll_interval)


class TrailingStopEngine:
    """Launch trailing-stop workers for parsed orders."""

    def __init__(
        self,
        client_factory: Callable[[], Any],
        poll_interval: float = 1.0,
        sleep_fn: Callable[[float], None] = time.sleep,
    ) -> None:
        self._client_factory = client_factory
        self._poll_interval = poll_interval
        self._sleep_fn = sleep_fn

    def start(self, order: ParsedOrder) -> None:
        config = self._build_config(order)
        worker = threading.Thread(target=self._run_worker, args=(config,), daemon=True)
        worker.start()

    def _build_config(self, order: ParsedOrder) -> TrailingStopConfig:
        if not order.callback:
            raise TrailingStopError("Aucun callback fourni pour le trailing stop.")

        try:
            callback_ratio = Decimal(order.callback) / Decimal("100")
        except InvalidOperation as exc:  # pragma: no cover - parser already validates numbers
            raise TrailingStopError("Callback invalide.") from exc
        if callback_ratio <= 0:
            raise TrailingStopError("Le callback doit être strictement positif.")

        activation_price: Optional[Decimal] = None
        if order.activation_price is not None:
            try:
                activation_price = Decimal(order.activation_price)
            except InvalidOperation as exc:  # pragma: no cover - parser already valide
                raise TrailingStopError("Prix d'activation invalide.") from exc
            if activation_price <= 0:
                raise TrailingStopError("Le prix d'activation doit être supérieur à zéro.")

        return TrailingStopConfig(
            side=order.side,
            symbol=order.symbol,
            quantity=order.quantity,
            callback_ratio=callback_ratio,
            activation_price=activation_price,
        )

    def _run_worker(self, config: TrailingStopConfig) -> None:
        client = self._client_factory()
        try:
            self._run_trailing(config, client)
        except TrailingStopError:
            raise
        except Exception as exc:  # pragma: no cover - defensive logging
            LOGGER.exception("Erreur inattendue dans le trailing stop pour %s: %s", config.symbol, exc)
        finally:
            try:
                client.close_connection()
            except Exception:  # pragma: no cover - defensive close
                pass

    def _run_trailing(self, config: TrailingStopConfig, client: Any) -> None:
        def get_price() -> Decimal:
            ticker = client.get_symbol_ticker(symbol=config.symbol)
            price_str = ticker.get("price")
            if price_str is None:
                raise TrailingStopError("Réponse de prix inattendue depuis Binance.")
            try:
                return Decimal(price_str)
            except InvalidOperation as exc:
                raise TrailingStopError("Prix renvoyé par Binance invalide.") from exc

        def place_order() -> None:
            try:
                client.create_order(
                    symbol=config.symbol,
                    side=config.side,
                    type="MARKET",
                    quantity=config.quantity,
                )
            except Exception as exc:  # pragma: no cover - dependent on live API
                LOGGER.exception("Échec de l'exécution de l'ordre trailing pour %s: %s", config.symbol, exc)
                raise

        run_trailing_loop(
            config=config,
            get_price=get_price,
            place_market_order=place_order,
            sleep_fn=self._sleep_fn,
            poll_interval=self._poll_interval,
            logger=LOGGER,
        )


__all__ = [
    "TrailingStopEngine",
    "TrailingStopError",
    "run_trailing_loop",
    "TrailingStopConfig",
]
