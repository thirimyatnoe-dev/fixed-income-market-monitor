"""Fetch and validate daily US Treasury yields (percentage points)."""

from datetime import datetime
import math
import xml.etree.ElementTree as ET

import requests

URL = "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml"
NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "m": "http://schemas.microsoft.com/ado/2007/08/dataservices/metadata",
    "d": "http://schemas.microsoft.com/ado/2007/08/dataservices",
}


class TreasuryDataError(ValueError):
    """The Treasury response cannot safely be imported."""


def get_treasury_data(year=None):
    year = datetime.now().year if year is None else year
    response = requests.get(
        URL,
        params={"data": "daily_treasury_yield_curve", "field_tdr_date_value": year},
        timeout=30,
    )
    response.raise_for_status()
    try:
        root = ET.fromstring(response.content)
    except ET.ParseError as exc:
        raise TreasuryDataError("Treasury returned invalid XML.") from exc
    if root.tag != f"{{{NS['atom']}}}feed":
        raise TreasuryDataError("Treasury response is not an Atom feed.")
    entries = root.findall("atom:entry", NS)
    if not entries:
        raise TreasuryDataError(f"No Treasury observations returned for {year}.")
    return entries


def parse_treasury_data(entries):
    """Require a valid date and all four finite yields; reject partial imports."""
    records = []
    dates = set()
    for index, entry in enumerate(entries, start=1):
        properties = entry.find("atom:content/m:properties", NS)
        if properties is None:
            raise TreasuryDataError(f"Observation {index}: missing properties.")

        def required_text(field):
            element = properties.find(f"d:{field}", NS)
            if element is None or element.get(f"{{{NS['m']}}}null") == "true" or not (element.text or "").strip():
                raise TreasuryDataError(f"Observation {index}: missing {field}.")
            return element.text.strip()

        try:
            observation_date = datetime.fromisoformat(required_text("NEW_DATE")).date()
        except ValueError as exc:
            raise TreasuryDataError(f"Observation {index}: invalid or missing date.") from exc
        if observation_date in dates:
            raise TreasuryDataError(f"Duplicate Treasury date: {observation_date}.")
        record = {"date": observation_date}
        for maturity in ("2Y", "5Y", "10Y", "30Y"):
            field = f"BC_{maturity[:-1]}YEAR"
            try:
                value = float(required_text(field))
            except ValueError as exc:
                raise TreasuryDataError(f"{observation_date}: invalid or missing {field}.") from exc
            if not math.isfinite(value):
                raise TreasuryDataError(f"{observation_date}: non-finite {field}.")
            record[maturity] = value
        records.append(record)
        dates.add(observation_date)
    if not records:
        raise TreasuryDataError("No Treasury observations to import.")
    return sorted(records, key=lambda record: record["date"])
