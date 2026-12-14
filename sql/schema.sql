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

CREATE OR REPLACE VIEW returns AS
SELECT
    ticker,
    date,
    close,
    LN(close /LAG(close) OVER (PARTITION BY ticker ORDER BY date)) AS log_return
FROM prices;

CREATE TABLE IF NOT EXISTS shocks (
    ticker          TEXT NOT NULL,
    date            DATE NOT NULL,
    r               DOUBLE PRECISION NOT NULL,
    beta            DOUBLE PRECISION NOT NULL,
    abnormal        DOUBLE PRECISION NOT NULL,
    z               DOUBLE PRECISION NOT NULL,
    excluded_reason TEXT,
    info_8k         BOOLEAN,
    car_1           DOUBLE PRECISION,
    car_5           DOUBLE PRECISION,
    car_10          DOUBLE PRECISION,
    car_20          DOUBLE PRECISION,
    max_rev_10      DOUBLE PRECISION,
    PRIMARY KEY (ticker, date )
);

CREATE TABLE IF NOT EXISTS forward_log (
    model_version TEXT NOT NULL,
    ticker TEXT NOT NULL,
    date DATE NOT NULL,
    abnormal DOUBLE PRECISION NOT NULL,
    z DOUBLE PRECISION NOT NULL,
    info_8k BOOLEAN NOT NULL,
    item_type TEXT NOT NULL,
    rel_volume DOUBLE PRECISION,
    prior DOUBLE PRECISION,
    posterior DOUBLE PRECISION NOT NULL,
    score_full DOUBLE PRECISION NOT NULL,
    score_size DOUBLE PRECISION NOT NULL,
    scored_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    max_rev_10 DOUBLE PRECISION,
    reverted BOOLEAN,
    outcome_filled_at TIMESTAMPTZ,
    PRIMARY KEY (model_version, ticker, date)
);