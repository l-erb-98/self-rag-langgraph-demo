-- strukturierte Vertragsdaten fuer den DB-Pfad des Agenten

DROP TABLE IF EXISTS memberships;
DROP TABLE IF EXISTS contracts;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    name        TEXT NOT NULL
);

CREATE TABLE contracts (
    contract_id INTEGER PRIMARY KEY,
    name        TEXT NOT NULL,
    type        TEXT NOT NULL,          -- Rahmenvertrag, Einzelvertrag
    start_date  TEXT NOT NULL,
    end_date    TEXT NOT NULL,
    status      TEXT NOT NULL           -- aktiv, abgelaufen
);

CREATE TABLE memberships (
    membership_id INTEGER PRIMARY KEY,
    customer_id   INTEGER NOT NULL REFERENCES customers(customer_id),
    contract_id   INTEGER NOT NULL REFERENCES contracts(contract_id),
    joined_date   TEXT NOT NULL,
    status        TEXT NOT NULL         -- aktiv, ausstehend, widerrufen, gekuendigt
);

INSERT INTO customers (customer_id, name) VALUES
    (1, 'Musterbau GmbH'),
    (2, 'Nordlicht Handels AG'),
    (3, 'Alpentech GmbH');

INSERT INTO contracts (contract_id, name, type, start_date, end_date, status) VALUES
    (101, 'Rahmenvertrag IT-Hardware 2026', 'Rahmenvertrag', '2026-01-01', '2026-12-31', 'aktiv'),
    (102, 'Rahmenvertrag Buerobedarf 2026',  'Rahmenvertrag', '2026-01-01', '2026-12-31', 'aktiv'),
    (103, 'Rahmenvertrag Logistik 2025',     'Rahmenvertrag', '2025-01-01', '2025-12-31', 'abgelaufen'),
    (104, 'Rahmenvertrag Energie 2026',      'Rahmenvertrag', '2026-04-01', '2027-03-31', 'aktiv');

INSERT INTO memberships (membership_id, customer_id, contract_id, joined_date, status) VALUES
    (1, 1, 101, '2026-01-15', 'aktiv'),
    (2, 1, 102, '2026-02-01', 'aktiv'),
    (3, 1, 104, '2026-05-20', 'ausstehend'),
    (4, 2, 101, '2026-01-20', 'aktiv'),
    (5, 2, 103, '2025-03-01', 'gekuendigt'),
    (6, 3, 102, '2026-02-10', 'aktiv'),
    (7, 3, 104, '2026-04-05', 'widerrufen');
