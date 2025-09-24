from __future__ import annotations

import logging
from decimal import Decimal
from typing import Iterator

import pytest

from microserveur._command_parser import ParsedOrder
from microserveur.trailing import (
    TrailingStopConfig,
    TrailingStopError,
    TrailingStopEngine,
    run_trailing_loop,
)


class PriceFeed:
    def __init__(self, prices: Iterator[Decimal]) -> None:
        self._prices = iter(prices)

    def __call__(self) -> Decimal:
        try:
            return next(self._prices)
        except StopIteration as exc:  # pragma: no cover - defensive in tests
            raise RuntimeError("Price feed exhausted") from exc


def noop_sleep(_: float) -> None:
    return None


def test_trailing_sell_triggers_after_price_drop() -> None:
    config = TrailingStopConfig(
        side="SELL",
        symbol="BTCUSDT",
        quantity="0.5",
        callback_ratio=Decimal("0.01"),
        activation_price=Decimal("101"),
    )

    prices = PriceFeed(
        [
            Decimal("99"),
            Decimal("100"),
            Decimal("101"),
            Decimal("103"),
            Decimal("102"),
            Decimal("101"),
            Decimal("100"),
        ]
    )

    triggered: list[bool] = []

    def mark_triggered() -> None:
        triggered.append(True)

    run_trailing_loop(
        config=config,
        get_price=prices,
        place_market_order=mark_triggered,
        sleep_fn=noop_sleep,
        poll_interval=0.0,
        logger=logging.getLogger("test.trailing"),
    )

    assert triggered, "Trailing stop should have fired a market order"


def test_trailing_sell_without_activation_starts_immediately() -> None:
    config = TrailingStopConfig(
        side="SELL",
        symbol="ETHUSDT",
        quantity="1",
        callback_ratio=Decimal("0.02"),
        activation_price=None,
    )

    prices = PriceFeed(
        [
            Decimal("2000"),
            Decimal("2050"),
            Decimal("2100"),
            Decimal("2058"),
            Decimal("2050"),
            Decimal("2030"),
        ]
    )

    triggered: list[bool] = []

    def mark_triggered() -> None:
        triggered.append(True)

    run_trailing_loop(
        config=config,
        get_price=prices,
        place_market_order=mark_triggered,
        sleep_fn=noop_sleep,
        poll_interval=0.0,
        logger=logging.getLogger("test.trailing"),
    )

    assert triggered, "Trailing stop should trigger without activation price"


def test_trailing_buy_not_supported() -> None:
    config = TrailingStopConfig(
        side="BUY",
        symbol="BTCUSDT",
        quantity="0.1",
        callback_ratio=Decimal("0.01"),
        activation_price=None,
    )

    with pytest.raises(TrailingStopError):
        run_trailing_loop(
            config=config,
            get_price=lambda: Decimal("100"),
            place_market_order=lambda: None,
            sleep_fn=noop_sleep,
            poll_interval=0.0,
            logger=logging.getLogger("test.trailing"),
        )


def test_engine_build_config_validates_values() -> None:
    engine = TrailingStopEngine(lambda: None, poll_interval=0.0, sleep_fn=noop_sleep)
    parsed = ParsedOrder(
        side="SELL",
        symbol="BTCUSDT",
        order_type="MARKET",
        quantity="1",
        callback="1.5",
        activation_price="25000",
    )

    config = engine._build_config(parsed)

    assert config.callback_ratio == Decimal("0.015")
    assert config.activation_price == Decimal("25000")


def test_engine_build_config_rejects_non_positive_callback() -> None:
    engine = TrailingStopEngine(lambda: None)
    parsed = ParsedOrder(
        side="SELL",
        symbol="BTCUSDT",
        order_type="MARKET",
        quantity="1",
        callback="0",
    )

    with pytest.raises(TrailingStopError):
        engine._build_config(parsed)
