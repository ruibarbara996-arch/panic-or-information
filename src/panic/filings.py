def parse_filings(block, ticker, min_date):
    rows=[]
    for form, accession, date, accepted, items in zip(
        block['form'], block['accessionNumber'], block['filingDate'],
        block['acceptanceDateTime'], block['items']
    ):
        if form == '8-K' and date>= min_date:
            rows.append((ticker, accession, date, accepted, items))
    return rows

if __name__=='__main__':
    fake= {
        'form': ['8-K', '10-Q', '8-K'],
        'accessionNumber': ['a1','a2','a3'],
        'filingDate': ['2020-05-01', '2020-05-02','2015-01-01'],
        'acceptanceDateTime': [
            '2020-05-01T21:00:00.000Z',
            '2020-05-02T21:00:00.000Z',
            '2025-01-01T21:00:00.000Z',
        ],
        'items': ['2.02', '','5.02'],
    }
    print(parse_filings(fake,'TEST', '2016-01-01'))