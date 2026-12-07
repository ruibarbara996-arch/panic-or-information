from filings import parse_filings, save_filings
from db import get_connection


FAKE = {
    'form': ['8-K', '10-Q', '8-K'],
    'accessionNumber': ['a1', 'a2', 'a3'],
    'filingDate': ['2020-05-01', '2020-05-02', '2015-01-01'],
    'acceptanceDateTime': [
        '2020-05-01T21:00:00.000Z',
        '2020-05-02T21:00:00.000Z',
        '2015-01-01T21:00:00.000Z',
    ],
    'items': ['2.02', '', '5.02'],
}

def test_parse_filings_keeps_only_8k_after_min_date():
    rows = parse_filings(FAKE, 'TEST', '2016-01-01')
    assert rows == [('TEST', 'a1', '2020-05-01','2020-05-01T21:00:00.000Z', '2.02')]


def test_save_filings_twice_creates_no_duplicates():
    row= ('TEST', 'dup1', '2020-05-01', '2020-05-01T21:00:00.000Z', '2.02')
    with get_connection() as conn:
        conn.execute("DELETE FROM filings WHERE ticker = 'TEST'")
    try:
        save_filings([row])
        save_filings([row])
        with get_connection() as conn:
            count=conn.execute(
                "SELECT COUNT(*) FROM filings WHERE ticker = 'TEST'"
            ).fetchone()[0]
        assert count == 1
    finally:
        with get_connection() as conn:
            conn.execute("DELETE FROM filings WHERE ticker = 'TEST'")