import requests
import xml.etree.ElementTree as ET

url = "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml?data=daily_treasury_yield_curve&field_tdr_date_value=2026"

response = requests.get(url)
print(response.status_code)

root = ET.fromstring(response.text)
print(root.tag)

entries = root.findall("{http://www.w3.org/2005/Atom}entry")
print(len(entries))

first_entry = entries[0]
print(first_entry.tag)

content = first_entry.find("{http://www.w3.org/2005/Atom}content")
print(content.tag)

properties = content.find(
    "{http://schemas.microsoft.com/ado/2007/08/dataservices/metadata}properties"
)

print(properties.tag)

date_element = properties.find(
    "{http://schemas.microsoft.com/ado/2007/08/dataservices}NEW_DATE"
)
print(date_element.text)

yield_10_year_element = properties.find(
    "{http://schemas.microsoft.com/ado/2007/08/dataservices}BC_10YEAR"
)
print(yield_10_year_element.text)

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

print("2Y:", yield_2_year.text)
print("5Y:", yield_5_year.text)
print("10Y:", yield_10_year.text)
print("30Y:", yield_30_year.text)