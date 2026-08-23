import requests
import xml.etree.ElementTree as ET
from datetime import datetime

url = "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml?data=daily_treasury_yield_curve&field_tdr_date_value=2026"

def get_treasury_data():  
    response = requests.get(url)
    root = ET.fromstring(response.text)

    entries = root.findall("{http://www.w3.org/2005/Atom}entry")

    return entries
    
def parse_treasury_data(entries):

    records = []

    for entry in entries:
        content = entry.find(
            "{http://www.w3.org/2005/Atom}content"
        )

        properties = content.find(
            "{http://schemas.microsoft.com/ado/2007/08/dataservices/metadata}properties"
        )

        date_element = properties.find(
            "{http://schemas.microsoft.com/ado/2007/08/dataservices}NEW_DATE"
        )

        yield_2_year = properties.find(
            "{http://schemas.microsoft.com/ado/2007/08/dataservices}BC_2YEAR"
        )

        yield_5_year = properties.find(
            "{http://schemas.microsoft.com/ado/2007/08/dataservices}BC_5YEAR"
        )

        yield_10_year = properties.find(
            "{http://schemas.microsoft.com/ado/2007/08/dataservices}BC_10YEAR"
        )

        yield_30_year = properties.find(
            "{http://schemas.microsoft.com/ado/2007/08/dataservices}BC_30YEAR"
        )

        record = {
            "date": datetime.fromisoformat(date_element.text).date(),
            "2Y": float(yield_2_year.text),
            "5Y": float(yield_5_year.text),
            "10Y": float(yield_10_year.text),
            "30Y": float(yield_30_year.text)
        }

        records.append(record)

    return records

entries = get_treasury_data()
records = parse_treasury_data(entries)

print(len(records))
print(records[0])