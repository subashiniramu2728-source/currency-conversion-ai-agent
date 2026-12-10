
import requests

def get_exchange_rate(from_currency, to_currency):
    url = f"https://api.frankfurter.dev/v2/rate/{from_currency}/{to_currency}"

    response = requests.get(url, timeout=10)

    if response.status_code == 200:
        data = response.json()
        return data
    else:
        print("Error:", response.status_code)
        return None


# Test the API
result = get_exchange_rate("USD", "INR")

print("Exchange Rate Information:")
print(result)
