"""Canonical OHLCV data structures."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Candle:
    """OHLCV candle (timestamp, open, high, low, close, volume).
    
    Immutable - frozen=True prevents accidental mutations.
    """
    ts: int  # Unix timestamp (milliseconds)
    open: float
    high: float
    low: float
    close: float
    volume: float

    def __repr__(self) -> str:
        return (
            f"Candle(ts={self.ts}, o={self.open}, h={self.high}, "
            f"l={self.low}, c={self.close}, v={self.volume})"
        )
