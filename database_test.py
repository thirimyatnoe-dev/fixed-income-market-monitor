import sqlite3

connection = sqlite3.connect("market_data.db")

cursor = connection.cursor()

cursor.execute("""
    SELECT COUNT(*) FROM treasury_yields
""")

count = cursor.fetchone()[0]

print("Rows in database:", count)

connection.close()