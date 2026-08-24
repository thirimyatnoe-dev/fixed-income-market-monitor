import sqlite3
from data_loader import get_treasury_data, parse_treasury_data


connection = sqlite3.connect("market_data.db")

cursor = connection.cursor()


cursor.execute("""
    CREATE TABLE IF NOT EXISTS treasury_yields (
        date TEXT PRIMARY KEY,
        yield_2y REAL,
        yield_5y REAL,
        yield_10y REAL,
        yield_30y REAL
    )
""")

connection.commit()


entries = get_treasury_data()
records = parse_treasury_data(entries)

print(len(records))


for record in records:
    cursor.execute("""
        INSERT OR IGNORE INTO treasury_yields (
            date,
            yield_2y,
            yield_5y,
            yield_10y,
            yield_30y
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        record["date"].isoformat(),
        record["2Y"],
        record["5Y"],
        record["10Y"],
        record["30Y"]
    ))

connection.commit()


cursor.execute("""
    SELECT COUNT(*) FROM treasury_yields
""")

print(cursor.fetchone())


connection.close()