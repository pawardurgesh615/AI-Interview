
import sqlite3
from datetime import datetime

source = sqlite3.connect("interviews.db")

backup_name = (
    f"interviews_backup_"
    f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
)

destination = sqlite3.connect(backup_name)

source.backup(destination)

destination.close()
source.close()

print("Database backup created:", backup_name)
