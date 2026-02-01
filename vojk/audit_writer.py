"""Audit logging with SHA256 hashing."""
import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List
from .canonical_ohlcv import Candle


class AuditWriter:
    """Write audit logs in JSONL format.
    
    Note: RUN_HASH is calculated separately by calc_run_hash() function,
    which uses canonical JSON format for deterministic results.
    """
    
    def __init__(self, filepath: str):
        """Initialize audit writer.
        
        Args:
            filepath: Path to output JSONL file
        """
        self.filepath = Path(filepath)
        self.filepath.parent.mkdir(parents=True, exist_ok=True)
        self.entries: List[Dict[str, Any]] = []
    
    def log(self, event_type: str, data: Dict[str, Any]) -> None:
        """Log an event.
        
        Args:
            event_type: Type of event (e.g., "CANDLE_PROCESS")
            data: Event data dictionary
        """
        # Note: Omit timestamp for deterministic hashing
        # Timestamp is only for audit trail visibility, not for hashing
        entry = {
            "type": event_type,
            "data": data
        }
        self.entries.append(entry)
    
    def write(self) -> None:
        """Write all entries to JSONL file."""
        with open(self.filepath, 'w', encoding='utf-8') as f:
            for entry in self.entries:
                f.write(json.dumps(entry) + '\n')
