from pathlib import Path
import sys

# Ensure backend is on path
backend_dir = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_dir))

from models.database import get_db, DATABASE_PATH

print("Database path being used by app:")
print("  ", DATABASE_PATH)

with get_db() as conn:
    row = conn.execute(
        "SELECT name, sql FROM sqlite_master WHERE type='table' AND name='profiles'"
    ).fetchone()

    if row:
        print("\nCurrent 'profiles' table schema:\n")
        print(row["sql"])
    else:
        print("\nNo 'profiles' table found in this database.")