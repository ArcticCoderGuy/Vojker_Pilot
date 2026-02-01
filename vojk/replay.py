"""Replay engine - process candles and generate audit logs."""
import json
import hashlib
import sys
from pathlib import Path
from .canonical_ohlcv import Candle
from .csv_loader import load_csv
from .audit_writer import AuditWriter


def calc_run_hash(audit_path: str) -> str:
    """Calculate SHA256 hash of audit log, excluding RUN_START/RUN_END.
    
    Uses canonical JSON format (sort_keys, minimal separators) for determinism.
    
    Args:
        audit_path: Path to JSONL audit file
        
    Returns:
        Hexadecimal SHA256 hash
    """
    h = hashlib.sha256()
    with open(audit_path, "r", encoding="utf-8") as f:
        for line in f:
            ev = json.loads(line)
            if ev.get("type") in {"RUN_START", "RUN_END"}:
                continue
            # Canonical JSON: sort_keys + minimal separators
            payload = json.dumps(ev, sort_keys=True, separators=(",", ":"))
            h.update(payload.encode("utf-8"))
            h.update(b"\n")
    return h.hexdigest()


def replay(csv_path: str, symbol: str, timeframe: str) -> str:
    """Replay candles from CSV and generate audit log.
    
    Args:
        csv_path: Path to CSV file with candle data
        symbol: Symbol name (e.g., "EURUSD")
        timeframe: Timeframe (e.g., "M1")
        
    Returns:
        RUN_HASH (SHA256 of the run)
    """
    # Load candles
    candles = load_csv(csv_path)
    print(f"Loaded {len(candles)} candles from {csv_path}")
    
    # Create audit writer
    audit_path = Path(csv_path).stem  # e.g., "EURUSD_M1" from "EURUSD_M1.csv"
    audit_file = Path("exports") / f"{audit_path}_audit.jsonl"
    
    # Delete old audit file if it exists (fresh start)
    if audit_file.exists():
        audit_file.unlink()
    
    writer = AuditWriter(str(audit_file))
    
    # Log run start
    writer.log("RUN_START", {
        "symbol": symbol,
        "timeframe": timeframe,
        "candle_count": len(candles),
        "csv_path": csv_path
    })
    
    # Process each candle
    for idx, candle in enumerate(candles):
        writer.log("CANDLE_PROCESS", {
            "index": idx,
            "ts": candle.ts,
            "open": candle.open,
            "high": candle.high,
            "low": candle.low,
            "close": candle.close,
            "volume": candle.volume
        })
    
    # Write audit log
    writer.write()
    
    # Calculate RUN_HASH from log file (canonical deterministic hash)
    run_hash = calc_run_hash(str(audit_file))
    
    print(f"Audit log written to: {audit_file}")
    print(f"RUN_HASH: {run_hash}")
    
    return run_hash


def main():
    """CLI entry point."""
    if len(sys.argv) != 4:
        print("Usage: python -m vojk.replay <csv_path> <symbol> <timeframe>")
        print("Example: python -m vojk.replay data/EURUSD_M1.csv EURUSD M1")
        sys.exit(1)
    
    csv_path = sys.argv[1]
    symbol = sys.argv[2]
    timeframe = sys.argv[3]
    
    run_hash = replay(csv_path, symbol, timeframe)
    print(f"\nRun completed successfully!")
    print(f"Final RUN_HASH: {run_hash}")


if __name__ == "__main__":
    main()
