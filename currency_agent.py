
import requests
import streamlit as st

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_groq import ChatGroq

# Load Groq API key from .env
load_dotenv()

# Connect to faster Groq AI model
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0
)


# Cache exchange rates for one hour
@st.cache_data(ttl=3600)
def fetch_exchange_rate(from_currency, to_currency):

    url = (
        f"https://api.frankfurter.dev/v2/rate/"
        f"{from_currency}/{to_currency}"
    )

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()

    except requests.exceptions.Timeout:
        return "Error: Exchange rate API timed out."

    except requests.exceptions.RequestException:
        return "Error: Unable to connect to exchange rate API."

    except ValueError:
        return "Error: Invalid API response."

    if "rate" not in data:
        return "Error: Exchange rate unavailable. Check currency codes."

    return {
        "date": data["date"],
        "from_currency": from_currency,
        "to_currency": to_currency,
        "rate": data["rate"]
    }


# TOOL 1: Exchange rate tool
@tool
def get_exchange_rate(from_currency: str, to_currency: str):
    """Get the latest available exchange rate between two currencies."""

    from_currency = from_currency.upper().strip()
    to_currency = to_currency.upper().strip()

    return fetch_exchange_rate(from_currency, to_currency)


# TOOL 2: Calculator tool
@tool
def currency_calculator(amount: float, exchange_rate: float):
    """Calculate the converted currency amount."""

    return round(amount * exchange_rate, 2)


# Create Currency Conversion AI Agent
agent = create_agent(
    model=llm,
    tools=[
        get_exchange_rate,
        currency_calculator
    ],
    system_prompt="""
    You are a fast and accurate Currency Conversion AI Agent.

    Instructions:
    1. Understand the user's currency conversion request.
    2. Identify the amount and currency codes.
    3. Call get_exchange_rate to get the exchange rate.
    4. Call currency_calculator to calculate the result.
    5. Give a short and clear response.

    Include:
    - Original amount
    - Converted amount
    - Exchange rate
    - Rate date

    Never invent exchange rates.
    If a currency code is invalid, explain politely.
    If information is missing, ask the user.

    Important:
    Exchange rates are reference rates, not continuously
    updated live market prices.
    """
)
