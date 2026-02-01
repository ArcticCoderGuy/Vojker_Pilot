# Vojker Pilot – Trading Engine

Deterministic OHLCV candle processor with SHA256-based audit logging.

---

## 🎯 Tavoite

Lukea CSV-tiedostosta markkinoinnin hintadataa (candles), prosessoida ne ja tuottaa:

1. **Audit-loki** (JSONL format) – kaikki tapahtumat järjestyksessä
2. **RUN_HASH** (SHA256) – täsmälleen sama joka ajon jälkeen, jos data on sama

---

## 📊 Projektirakenteen

```
vojk/
├── __init__.py              # Package init
├── canonical_ohlcv.py       # Candle dataclass
├── csv_loader.py            # CSV → Candle objects
├── audit_writer.py          # JSONL writer
├── replay.py                # Main processor + CLI
├── engine.py                # (Placeholder)
data/                         # Input CSV files
exports/                      # Output JSONL audit logs
tests/                        # Unit tests (planned)
```

---

## 🔧 Asennus

### 1. Virtual Environment

```powershell
# Luo venv
python -m venv .venv

# Aktivoi (Windows PowerShell)
.\.venv\Scripts\Activate.ps1
```

### 2. Testaa

```powershell
# Varmista import-ketju
python -c "import vojk; import vojk.replay; print('OK')"
```

---

## 🚀 Käyttö

### CLI

```powershell
python -m vojk.replay <csv_path> <symbol> <timeframe>
```

**Esimerkki:**

```powershell
python -m vojk.replay data/EURUSD_M1.csv EURUSD M1
```

**Output:**

```
Loaded 3 candles from data/EURUSD_M1.csv
Audit log written to: exports\EURUSD_M1_audit.jsonl
RUN_HASH: 9f46ab0a5263738a1844c700e00bc62ce26e1a26106f7a2f54632fcfec8bfe0d

Run completed successfully!
Final RUN_HASH: 9f46ab0a5263738a1844c700e00bc62ce26e1a26106f7a2f54632fcfec8bfe0d
```

✅ **Determinismi varmistettu: kaksi identtistä ajoa tuottaa saman RUN_HASH:in**

### CSV Format

Ei headeria. Sarakkeet: `ts,open,high,low,close,volume`

```csv
1000,1.0500,1.0505,1.0499,1.0502,1000
1001,1.0502,1.0510,1.0501,1.0508,1500
1002,1.0508,1.0512,1.0506,1.0510,1200
```

---

## 🔍 Moduulit

### `canonical_ohlcv.py`

Määrittelee `Candle` dataclass:in.

```python
@dataclass(frozen=True)
class Candle:
    ts: int      # Unix timestamp (ms)
    open: float
    high: float
    low: float
    close: float
    volume: float
```

**Ominaisuudet:**

- ✅ Type hints täydelliset
- ✅ frozen=True (immutable)
- ✅ Custom **repr**

---

### `csv_loader.py`

Lukee CSV-tiedoston ja muuntaa Candle-objekteiksi.

```python
candles = load_csv("data/EURUSD_M1.csv")
```

**Ominaisuudet:**

- ✅ UTF-8 encoding (kaikilla Windows-versioilla toimii)
- ✅ Sarakkeiden validointi (6 vaadittava, tai ValueError)
- ✅ Riittävä virheenkäsittely
- ✅ Kommenttirivit tukea (#-alkuiset)

**Virheet:**

- FileNotFoundError: CSV ei löydy
- ValueError: väärä sarakkeiden määrä tai tyyppivirhe

---

### `audit_writer.py`

Kirjoittaa JSONL-auditlokia.

```python
writer = AuditWriter("exports/audit.jsonl")
writer.log("CANDLE_PROCESS", {"ts": 1000, ...})
writer.write()
```

**Ominaisuudet:**

- ✅ JSONL format (yksi JSON per rivi)
- ✅ UTF-8 enkoodaus
- ✅ RUN_HASH lasketaan erillisesti (determinismi)

---

### `replay.py`

Pääprosessori.

```python
from vojk.replay import replay

run_hash = replay("data/EURUSD_M1.csv", "EURUSD", "M1")
print(run_hash)  # SHA256 string
```

**Funktiot:**

| Funktio                               | Tehtävä                                         |
| ------------------------------------- | ----------------------------------------------- |
| `calc_run_hash(audit_path)`           | Lukee JSONL:n ja laskee SHA256 (canonical JSON) |
| `replay(csv_path, symbol, timeframe)` | Pääprosessi                                     |
| `main()`                              | CLI entry point                                 |

**Hash-logiikka:**

1. Lukee audit-lokin rivi kerrallaan
2. Skipaa `RUN_START` / `RUN_END` rivit
3. Muuntaa loput canonical JSON:iin (sort_keys + minimal separators)
4. Laskee SHA256 deterministisesti

---

## 📋 Viimeaikainen Refactoring

### Korjattu (v0.1.0 → v0.2.0)

| Ongelma                                  | Ratkaisu                     | Tila |
| ---------------------------------------- | ---------------------------- | ---- |
| ❌ Kaksi eri hash-strategiaa             | ✅ Unified `calc_run_hash()` | Done |
| ❌ CSV: system encoding (cp1252 Windows) | ✅ Eksplisiitti UTF-8        | Done |
| ❌ Sarakkeiden validointi                | ✅ `len(parts) != 6` check   | Done |
| ⚠️ Candle mutaatio mahdollinen           | ✅ `frozen=True`             | Done |

### Vielä Tehtävä

| Kohde                    | Prioriteetti | Huomio                                      |
| ------------------------ | ------------ | ------------------------------------------- |
| Unit-testit (`tests/`)   | 🟡 Medium    | Kriittiset: `calc_run_hash()`, `load_csv()` |
| Logging moduuli          | 🟡 Medium    | Korvaa `print()` → `logging`                |
| Output-dir parametrointi | 🟡 Medium    | `replay(..., output_dir="exports")`         |
| Config file support      | 🔴 Low       | JSON/YAML config tuki                       |

---

## ✅ Testaus

### Determinismi testi

Kaksi identtistä ajoa → sama RUN_HASH:

```powershell
Write-Host "=== AJO 1 ==="; python -m vojk.replay data/EURUSD_M1.csv EURUSD M1 | Select-String "Final RUN_HASH"
Write-Host "=== AJO 2 ==="; python -m vojk.replay data/EURUSD_M1.csv EURUSD M1 | Select-String "Final RUN_HASH"
```

Pitää näyttää:

```
=== AJO 1 ===
Final RUN_HASH: c360827aa494...

=== AJO 2 ===
Final RUN_HASH: c360827aa494...  ← Identtinen!
```

---

## 📦 Dependencies

Ei ulkoisia riippuvuuksia – puhtaat stdlib moduulit:

- `dataclasses` (Python 3.7+)
- `hashlib`
- `json`
- `pathlib`
- `datetime`

---

## 📝 Lisenssit

MIT License

---

## 👤 Tekijä

Vojker Pilot v0.2.0  
Feb 2026
