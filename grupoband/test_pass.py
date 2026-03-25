import psycopg2

try:
    conn = psycopg2.connect(
        dbname="postgres",
        user="postgres",
        password="postgres",
        host="localhost",
        port="5432"
    )
    print("Success: postgres")
    conn.close()
except Exception as e:
    print(f"Failed: postgres - {e}")

try:
    conn = psycopg2.connect(
        dbname="postgres",
        user="postgres",
        password="", # No password
        host="localhost",
        port="5432"
    )
    print("Success: empty")
    conn.close()
except Exception as e:
    print(f"Failed: empty - {e}")
