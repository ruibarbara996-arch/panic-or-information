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