from filings import parse_filings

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