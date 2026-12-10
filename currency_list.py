
import requests
from babel import Locale
from babel.core import get_global


def get_flag(country_code):
    if not country_code or len(country_code) != 2:
        return "🌐"

    return "".join(
        chr(ord(char) + 127397)
        for char in country_code.upper()
    )


def get_supported_currencies():
    url = "https://api.frankfurter.dev/v2/currencies"

    response = requests.get(url, timeout=15)
    response.raise_for_status()

    api_currencies = response.json()

    territory_currencies = get_global("territory_currencies")

    # Keep only currently used official currencies
    fiat_countries = {}

    for country, currency_list in territory_currencies.items():
        for currency, start, end, tender in currency_list:
            if tender and end is None:
                fiat_countries.setdefault(currency, country)

    # Preferred flags for commonly used currencies
    preferred_countries = {
        "USD": "US",
        "INR": "IN",
        "EUR": "DE",
        "GBP": "GB",
        "JPY": "JP",
        "AUD": "AU",
        "CAD": "CA",
        "CNY": "CN",
        "CHF": "CH",
        "SGD": "SG",
        "AED": "AE",
        "NZD": "NZ",
        "KRW": "KR",
        "BRL": "BR",
        "ZAR": "ZA",
    }

    result = {}

    for item in api_currencies:
        code = item["iso_code"]
        name = item["name"]

        if code not in fiat_countries:
            continue

        country = preferred_countries.get(
            code, fiat_countries[code]
        )

        flag = get_flag(country)

        result[f"{flag} {code} - {name}"] = code

    return result


if __name__ == "__main__":
    currencies = get_supported_currencies()

    print("Total official currencies:", len(currencies))

    for currency in currencies:
        print(currency)
