"""Audit logging with SHA256 hashing."""
import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List
from .canonical_ohlcv import Candle


class AuditWriter:
    """Write audit logs in JSONL format with SHA256 hashing."""
    
    def __init__(self, filepath: str):
        """Initialize audit writer.
        
        Args:
            filepath: Path to output JSONL file
        """
        self.filepath = Path(filepath)
        self.filepath.parent.mkdir(parents=True, exist_ok=True)
        self.entries: List[Dict[str, Any]] = []
        self._hasher = hashlib.sha256()
    
    def log(self, event_type: str, data: Dict[str, Any]) -> None:
        """Log an event.
        
        Args:
            event_type: Type of event (e.g., "CANDLE_PROCESS")
            data: Event data dictionary
        """
        entry = {
            "ts": datetime.utcnow().isoformat(),
            "type": event_type,
            "data": data
        }
        self.entries.append(entry)
        
        # Update hash with entry
        entry_bytes = json.dumps(entry, sort_keys=True).encode('utf-8')
        self._hasher.update(entry_bytes)
    
    def get_run_hash(self) -> str:
        """Get SHA256 hash of all logged entries.
        
        Returns:
            Hexadecimal SHA256 hash
        """
        return self._hasher.hexdigest()
    
    def write(self) -> str:
        """Write entries to JSONL file.
        
        Returns:
            The RUN_HASH (final SHA256)
        """
        run_hash = self.get_run_hash()
        
        with open(self.filepath, 'w') as f:
            for entry in self.entries:
                f.write(json.dumps(entry) + '\n')
            
            # Write final hash as metadata
            f.write(json.dumps({
                "ts": datetime.utcnow().isoformat(),
                "type": "RUN_COMPLETE",
                "data": {"RUN_HASH": run_hash}
            }) + '\n')
        
        return run_hash
