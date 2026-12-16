import sqlite3
from datetime import date, timedelta

FICHIER_BD = "erp_simule.db"


def connexion():
    conn = sqlite3.connect(FICHIER_BD)
    conn.row_factory = sqlite3.Row
    return conn
def creer_base():
    conn = connexion()
    c = conn.cursor()

    c.executescript("""
    DROP TABLE IF EXISTS clients;
    DROP TABLE IF EXISTS factures;
    DROP TABLE IF EXISTS relances;
    DROP TABLE IF EXISTS journal_audit;

    CREATE TABLE clients (
        id INTEGER PRIMARY KEY,
        nom TEXT NOT NULL,
        email TEXT,
        telephone TEXT
    );

    CREATE TABLE factures (
        numero TEXT PRIMARY KEY,
        client_id INTEGER REFERENCES clients(id),
        montant_dt REAL NOT NULL,
        date_echeance TEXT NOT NULL,
        payee INTEGER NOT NULL DEFAULT 0
    );

    CREATE TABLE relances (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        client_id INTEGER REFERENCES clients(id),
        message TEXT NOT NULL,
        date_relance TEXT NOT NULL
    );

    CREATE TABLE journal_audit (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        horodatage TEXT DEFAULT CURRENT_TIMESTAMP,
        agent TEXT NOT NULL,
        action TEXT NOT NULL,
        details TEXT,
        decision_humaine TEXT
    );
    """)
    aujourd_hui = date.today()

    def il_y_a(jours):
        return (aujourd_hui - timedelta(days=jours)).isoformat()

    def dans(jours):
        return (aujourd_hui + timedelta(days=jours)).isoformat()

    clients = [
        (1, "Garage Ben Salah", "contact@bensalah.tn", "+216 74 000 001"),
        (2, "Transport Trabelsi", "compta@trabelsi.tn", "+216 74 000 002"),
        (3, "Société Karray Auto", "finance@karray.tn", "+216 74 000 003"),
        (4, "Location Jlassi", "jlassi@location.tn", "+216 74 000 004"),
    ]
    factures = [
        ("FV-2026-001", 1, 1250.000, il_y_a(45), 0),
        ("FV-2026-002", 1, 380.500, il_y_a(10), 0),
        ("FV-2026-003", 2, 4200.000, il_y_a(75), 0),
        ("FV-2026-004", 2, 900.000, il_y_a(20), 1),
        ("FV-2026-005", 3, 2100.000, dans(15), 0),
        ("FV-2026-006", 4, 650.000, il_y_a(5), 0),
    ]

    c.executemany("INSERT INTO clients VALUES (?, ?, ?, ?)", clients)
    c.executemany("INSERT INTO factures VALUES (?, ?, ?, ?, ?)", factures)
    conn.commit()
    conn.close()
    print(f"Base '{FICHIER_BD}' créée avec {len(clients)} clients et {len(factures)} factures.")


if __name__ == "__main__":
    creer_base()