
def currency_calculator(amount, exchange_rate):
    converted_amount = amount * exchange_rate

    return round(converted_amount, 2)


# Test the calculator
result = currency_calculator(100, 92.5)

print("Converted Amount:", result)
