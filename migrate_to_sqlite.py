import sqlite3
import pandas as pd
from datetime import datetime

EXCEL_FILE = "product_serials_with_tracking_columns.xlsx"
DB_FILE = "verification.db"

# Read Excel
df = pd.read_excel(EXCEL_FILE)

# Create SQLite database
conn = sqlite3.connect(DB_FILE)
cursor = conn.cursor()

# Create table
cursor.execute('''
    CREATE TABLE IF NOT EXISTS serials (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        serial_no TEXT UNIQUE NOT NULL,
        created_at TEXT,
        is_active TEXT DEFAULT '1',
        scan_count INTEGER DEFAULT 0,
        first_scan_at TEXT,
        last_scan_at TEXT
    )
''')

# Insert data
for _, row in df.iterrows():
    cursor.execute('''
        INSERT OR REPLACE INTO serials 
        (serial_no, created_at, is_active, scan_count, first_scan_at, last_scan_at)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (
        str(row['Serial No']).strip(),
        row.get('Created At', datetime.now().isoformat()),
        str(row.get('Is Active', '1')).strip(),
        int(row.get('Scan Count', 0)),
        row.get('First Scan At', None),
        row.get('Last Scan At', None)
    ))

conn.commit()
conn.close()
print(f"Migration complete! Database created: {DB_FILE}")
print(f"Total records: {len(df)}")