"""CSV loader for OHLCV data."""
from pathlib import Path
from typing import List
from .canonical_ohlcv import Candle


def load_csv(filepath: str) -> List[Candle]:
    """Load OHLCV data from CSV.
    
    Expected CSV format (no header):
    ts,open,high,low,close,volume
    
    Args:
        filepath: Path to CSV file
        
    Returns:
        List of Candle objects
    """
    candles = []
    path = Path(filepath)
    
    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {filepath}")
    
    with open(path, 'r') as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            try:
                parts = line.split(',')
                candle = Candle(
                    ts=int(parts[0]),
                    open=float(parts[1]),
                    high=float(parts[2]),
                    low=float(parts[3]),
                    close=float(parts[4]),
                    volume=float(parts[5])
                )
                candles.append(candle)
            except (ValueError, IndexError) as e:
                raise ValueError(f"Error parsing line {line_num}: {line}") from e
    
    return candles
