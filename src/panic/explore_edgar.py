import requests

headers={'User-Agent': 'Rui Barbara rui.barbara996@gmail.com'}

url='https://www.sec.gov/files/company_tickers.json'
companies = requests.get(url, headers=headers).json()

cik = None
for entry in companies.values():
    if entry['ticker']=='AAPL':
        cik = entry['cik_str']
print('CIK:', cik)

padded = str(cik).zfill(10)
data = requests.get(
    f'https://data.sec.gov/submissions/CIK{padded}.json', headers=headers
).json()
print(data.keys())

recent = data['filings']['recent']
print(recent.keys())

count=0
for form,date, accepted, items in zip(
    recent['form'], recent['filingDate'], recent['acceptanceDateTime'], recent['items']
):
    if form == '8-K':
        print(date, accepted, items)
        count += 1
        if count ==10:
            break


print('oldest filing date in recent:', recent['filingDate'][-1])
print('older files:', data['filings']['files'])