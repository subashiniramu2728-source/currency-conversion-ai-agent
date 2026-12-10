
import requests

from calculator_tool import currency_calculator


def get_exchange_rate(from_currency, to_currency):
    url = f"https://api.frankfurter.dev/v2/rate/{from_currency}/{to_currency}"

    response = requests.get(url, timeout=10)

    if response.status_code == 200:
        return response.json()
    else:
        return None


def convert_currency(amount, from_currency, to_currency):

    rate_data = get_exchange_rate(from_currency, to_currency)

    if rate_data is None:
        print("Unable to get exchange rate.")
        return

    exchange_rate = rate_data["rate"]

    converted_amount = currency_calculator(
        amount, exchange_rate
    )

    print("\n----- Currency Conversion Result -----")
    print("From:", from_currency)
    print("To:", to_currency)
    print("Amount:", amount)
    print("Exchange Rate:", exchange_rate)
    print("Converted Amount:", converted_amount)
    print("Rate Date:", rate_data["date"])


# Test the complete conversion
convert_currency(100, "USD", "INR")
