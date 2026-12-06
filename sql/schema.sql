CREATE TABLE IF NOT EXISTS prices (
    ticker  TEXT            NOT NULL,
    date    DATE            NOT NULL,
    open    NUMERIC (18,6)  NOT NULL,
    high    NUMERIC (18,6)  NOT NULL,
    low     NUMERIC (18,6)  NOT NULL,
    close   NUMERIC (18,6)  NOT NULL,
    volume  BIGINT NOT NULL,
    PRIMARY KEY (ticker, date)
);

CREATE TABLE IF NOT EXISTS news (
    id             BIGSERIAL PRIMARY KEY,
    source         TEXT NOT NULL,
    source_id      TEXT NOT NULL,
    ticker         TEXT NOT NULL,
    published_at   TIMESTAMPTZ NOT NULL,
    time_precision TEXT NOT NULL,
    headline       TEXT,
    url            TEXT,
    publisher      TEXT,
    UNIQUE (source, source_id, ticker)
);

CREATE TABLE IF NOT EXISTS filings (
    id                  BIGSERIAL PRIMARY KEY,
    ticker              TEXT NOT NULL,
    accession_number    TEXT NOT NULL,
    filing_date         DATE NOT NULL,
    accepted_at         TIMESTAMPTZ NOT NULL,
    items               TEXT,
    UNIQUE (ticker, accession_number)
);