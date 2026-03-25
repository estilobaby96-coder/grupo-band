import traceback
import database

try:
    print(database.fetch_quadras(1))
except Exception as e:
    print(f"ERROR: {e}")
