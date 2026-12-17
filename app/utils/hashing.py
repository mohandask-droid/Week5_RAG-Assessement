"""Task 1 - document hashing: same content = same hash = skip."""
import hashlib
from pathlib import Path


def file_hash(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
