
import streamlit as st
import pandas as pd
import requests

from currency_agent import agent, get_exchange_rate, currency_calculator
from currency_list import get_supported_currencies


# ---------------------------------
# PAGE CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="Travel Currency Assistant",
    page_icon="🌍",
    layout="wide"
)


# ---------------------------------
# CURRENCY DATA
# ---------------------------------

@st.cache_data(ttl=86400)
def load_currencies():
    return get_supported_currencies()


try:
    CURRENCIES = load_currencies()

    if not CURRENCIES:
        st.error("No currencies were returned by the currency API.")
        st.stop()

except Exception as e:
    st.error(f"Unable to load currencies: {e}")
    st.stop()


CURRENCY_NAMES = list(CURRENCIES.keys())

# Currency code to display name
CODE_TO_NAME = {
    code: name
    for name, code in CURRENCIES.items()
}

# Currency code to country flag
FLAGS = {
    code: name.split(" ", 1)[0]
    for name, code in CURRENCIES.items()
}


# ---------------------------------
# SESSION STATE
# ---------------------------------

default_from = CODE_TO_NAME.get("USD", CURRENCY_NAMES[0])
default_to = CODE_TO_NAME.get("INR", CURRENCY_NAMES[1])

if (
    "from_currency_select" not in st.session_state
    or st.session_state.from_currency_select not in CURRENCY_NAMES
):
    st.session_state.from_currency_select = default_from

if (
    "to_currency_select" not in st.session_state
    or st.session_state.to_currency_select not in CURRENCY_NAMES
):
    st.session_state.to_currency_select = default_to

if "pending_swap" not in st.session_state:
    st.session_state.pending_swap = False

if "pending_pair" not in st.session_state:
    st.session_state.pending_pair = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# ---------------------------------
# CALLBACK FUNCTIONS
# ---------------------------------

def request_swap():
    st.session_state.pending_swap = True


def request_pair(source_code, target_code):
    st.session_state.pending_pair = (
        source_code,
        target_code
    )


# ---------------------------------
# APPLY PENDING CURRENCY CHANGES
# ---------------------------------

if st.session_state.pending_swap:

    old_from = st.session_state.from_currency_select
    old_to = st.session_state.to_currency_select

    st.session_state.from_currency_select = old_to
    st.session_state.to_currency_select = old_from

    st.session_state.pending_swap = False


if st.session_state.pending_pair is not None:

    source_code, target_code = st.session_state.pending_pair

    if source_code in CODE_TO_NAME:
        st.session_state.from_currency_select = CODE_TO_NAME[source_code]

    if target_code in CODE_TO_NAME:
        st.session_state.to_currency_select = CODE_TO_NAME[target_code]

    st.session_state.pending_pair = None


# ---------------------------------
# PAGE DESIGN
# ---------------------------------

st.markdown("""
<style>

.main {
    background-color: #f5f8fc;
}

.title {
    font-size: 38px;
    font-weight: bold;
    color: #174ea6;
}

.subtitle {
    color: #64748b;
    font-size: 16px;
}

.result {
    background-color: #e8f2ff;
    padding: 28px;
    border-radius: 16px;
    text-align: center;
}

.big-flag {
    font-size: 55px;
}

</style>
""", unsafe_allow_html=True)


st.markdown(
    '<div class="title">🌍 Travel Currency Assistant</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Your smart AI companion for currency conversion around the world.</div>',
    unsafe_allow_html=True
)

st.divider()


# ---------------------------------
# FOUR TABS
# ---------------------------------

tab1, tab2, tab3, tab4 = st.tabs([
    "💱 Currency Converter",
    "🤖 AI Assistant",
    "📊 Currency Comparison",
    "📈 Historical Analysis"
])


# =================================
# TAB 1: CURRENCY CONVERTER
# =================================

with tab1:

    st.subheader("Convert Your Currency")

    st.caption(
        f"Choose from {len(CURRENCIES)} supported currency entries."
    )

    col1, swap_col, col2 = st.columns([5, 1, 5])

    with col1:

        from_currency_name = st.selectbox(
            "From Currency",
            CURRENCY_NAMES,
            key="from_currency_select"
        )

    with swap_col:

        st.write("")
        st.write("")

        st.button(
            "🔄",
            help="Swap currencies",
            on_click=request_swap
        )

    with col2:

        to_currency_name = st.selectbox(
            "To Currency",
            CURRENCY_NAMES,
            key="to_currency_select"
        )

    from_currency = CURRENCIES[from_currency_name]
    to_currency = CURRENCIES[to_currency_name]

    amount = st.number_input(
        "Enter Amount",
        min_value=0.01,
        value=100.0,
        step=10.0
    )

    flag_col1, flag_col2 = st.columns(2)

    with flag_col1:

        st.markdown(
            f'<div class="big-flag">{FLAGS[from_currency]}</div>',
            unsafe_allow_html=True
        )

        st.write(f"**{from_currency}**")

    with flag_col2:

        st.markdown(
            f'<div class="big-flag">{FLAGS[to_currency]}</div>',
            unsafe_allow_html=True
        )

        st.write(f"**{to_currency}**")

    if st.button("🔄 Convert Currency", type="primary"):

        try:

            if from_currency == to_currency:
                converted_amount = amount
                rate = 1.0
                rate_date = "Same currency"

            else:

                with st.spinner("Getting latest available exchange rate..."):

                    rate_data = get_exchange_rate.invoke({
                        "from_currency": from_currency,
                        "to_currency": to_currency
                    })

                if not isinstance(rate_data, dict):
                    st.error(str(rate_data))
                    rate_data = None

                if rate_data is not None:

                    rate = rate_data["rate"]

                    converted_amount = currency_calculator.invoke({
                        "amount": amount,
                        "exchange_rate": rate
                    })

                    rate_date = rate_data["date"]

            if from_currency == to_currency or rate_data is not None:

                st.markdown(
                    f"""
                    <div class="result">
                        <p>{FLAGS[from_currency]} {amount:,.2f} {from_currency}</p>
                        <h1 style="color:#174ea6;">
                            {FLAGS[to_currency]} {converted_amount:,.2f} {to_currency}
                        </h1>
                        <p>Converted Amount</p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                st.write(
                    f"**Exchange Rate:** 1 {from_currency} = {rate} {to_currency}"
                )

                st.write(f"**Rate Date:** {rate_date}")

                st.caption(
                    "Rates are reference rates from Frankfurter, "
                    "not continuously updated live market prices."
                )

        except Exception as e:
            st.error(f"Conversion failed: {e}")


    # ---------------------------------
    # POPULAR CURRENCY PAIRS
    # ---------------------------------

    st.divider()

    st.subheader("Popular Currency Pairs")

    popular_pairs = [
        ("🇺🇸 USD → 🇮🇳 INR", "USD", "INR"),
        ("🇪🇺 EUR → 🇮🇳 INR", "EUR", "INR"),
        ("🇬🇧 GBP → 🇮🇳 INR", "GBP", "INR"),
        ("🇸🇬 SGD → 🇮🇳 INR", "SGD", "INR"),
    ]

    cols = st.columns(4)

    for col, (label, source_code, target_code) in zip(
        cols, popular_pairs
    ):

        with col:

            if source_code in CODE_TO_NAME and target_code in CODE_TO_NAME:

                st.button(
                    label,
                    use_container_width=True,
                    on_click=request_pair,
                    args=(source_code, target_code)
                )


# =================================
# TAB 2: AI ASSISTANT
# =================================

with tab2:

    st.subheader("Ask Your AI Currency Assistant")

    st.write(
        "Ask questions naturally, such as "
        "'Convert 500 INR to USD'."
    )

    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_question = st.chat_input(
        "Ask me about currency conversion..."
    )

    if user_question:

        st.session_state.chat_history.append({
            "role": "user",
            "content": user_question
        })

        with st.chat_message("user"):
            st.markdown(user_question)

        with st.chat_message("assistant"):

            with st.spinner("AI is checking the exchange rate..."):

                try:

                    conversation = st.session_state.chat_history[-10:]

                    result = agent.invoke({
                        "messages": conversation
                    })

                    answer = result["messages"][-1].content

                except Exception as e:

                    answer = f"Sorry, something went wrong: {e}"

                st.markdown(answer)

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": answer
        })

    if st.button("🗑️ Clear Chat"):

        st.session_state.chat_history = []
        st.rerun()


# =================================
# TAB 3: CURRENCY COMPARISON
# =================================

with tab3:

    st.subheader("📊 Currency Comparison Dashboard")

    st.write(
        "Compare popular international currencies against the Indian Rupee."
    )

    comparison_currencies = [
        "USD",
        "EUR",
        "GBP",
        "JPY",
        "AUD",
        "CAD",
        "SGD",
        "AED",
        "CHF"
    ]

    if st.button("📈 Compare Exchange Rates", type="primary"):

        comparison_data = []
        errors = []

        with st.spinner("Collecting exchange rates..."):

            for currency in comparison_currencies:

                try:

                    rate_data = get_exchange_rate.invoke({
                        "from_currency": currency,
                        "to_currency": "INR"
                    })

                    if isinstance(rate_data, dict):

                        comparison_data.append({
                            "Currency": currency,
                            "Country Flag": FLAGS.get(currency, "🌐"),
                            "Exchange Rate (INR)": rate_data["rate"],
                            "Rate Date": rate_data["date"]
                        })

                    else:
                        errors.append(currency)

                except Exception:
                    errors.append(currency)

        if comparison_data:

            df = pd.DataFrame(comparison_data)

            st.success("Currency comparison completed!")

            st.caption(
                "The values below show how many Indian Rupees equal "
                "one unit of each currency."
            )

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            st.subheader("Exchange Rate Chart")

            chart_df = df.set_index("Currency")[
                ["Exchange Rate (INR)"]
            ]

            st.bar_chart(chart_df)

            st.write(
                f"**Rate Date:** {df['Rate Date'].iloc[0]}"
            )

            st.caption(
                "Rates are reference rates from Frankfurter, "
                "not continuously updated live market prices."
            )

        else:

            st.error(
                "Unable to retrieve exchange rates. Please try again."
            )

        if errors:

            st.warning(
                "Rates could not be retrieved for: "
                + ", ".join(errors)
            )


# =================================
# TAB 4: HISTORICAL ANALYSIS
# =================================

with tab4:

    st.subheader("📈 Historical Exchange Rate Analysis")
    st.write("Explore how an exchange rate changed over a selected date range.")

    hist_col1, hist_col2 = st.columns(2)

    with hist_col1:
        hist_base = st.selectbox(
            "Base Currency", sorted(CURRENCIES.values()),
            index=sorted(CURRENCIES.values()).index("USD") if "USD" in CURRENCIES.values() else 0,
            key="history_base"
        )

    with hist_col2:
        hist_quote = st.selectbox(
            "Target Currency", sorted(CURRENCIES.values()),
            index=sorted(CURRENCIES.values()).index("INR") if "INR" in CURRENCIES.values() else 0,
            key="history_quote"
        )

    hist_start, hist_end = st.columns(2)
    with hist_start:
        start_date = st.date_input("Start Date", value=pd.Timestamp.today().date() - pd.Timedelta(days=90), key="history_start")
    with hist_end:
        end_date = st.date_input("End Date", value=pd.Timestamp.today().date(), key="history_end")

    if st.button("🔎 Analyze Historical Rates", type="primary"):
        if start_date >= end_date:
            st.error("Please select an end date later than the start date.")
        elif hist_base == hist_quote:
            st.error("Please choose two different currencies.")
        else:
            try:
                base_code = hist_base
                quote_code = hist_quote
    
                params = {
                    "base": base_code,
                    "quotes": quote_code,
                    "from": start_date.isoformat(),
                    "to": end_date.isoformat()
                }
                with st.spinner("Loading historical exchange rates..."):
                    response = requests.get("https://api.frankfurter.dev/v2/rates", params=params, timeout=30)
                    response.raise_for_status()
                    historical_data = response.json()
                    

                if not historical_data:
                    st.warning("No historical rates were found for this date range. Try a different range.")
                else:
                    history_df = pd.DataFrame(historical_data)
                    history_df["date"] = pd.to_datetime(history_df["date"])
                    history_df = history_df.sort_values("date")
                    history_df = history_df.rename(columns={"date": "Date", "rate": "Exchange Rate"})
                    history_df = history_df[["Date", "Exchange Rate"]]

                    first_rate = float(history_df["Exchange Rate"].iloc[0])
                    last_rate = float(history_df["Exchange Rate"].iloc[-1])
                    highest_rate = float(history_df["Exchange Rate"].max())
                    lowest_rate = float(history_df["Exchange Rate"].min())
                    pct_change = ((last_rate - first_rate) / first_rate) * 100 if first_rate else 0

                    st.success(f"Historical analysis completed: {base_code} to {quote_code}")
                    m1, m2, m3, m4 = st.columns(4)
                    m1.metric("First Available Rate", f"{first_rate:.4f}")
                    m2.metric("Latest Rate", f"{last_rate:.4f}", f"{pct_change:+.2f}%")
                    m3.metric("Highest Rate", f"{highest_rate:.4f}")
                    m4.metric("Lowest Rate", f"{lowest_rate:.4f}")

                    st.subheader(f"{base_code} to {quote_code} - Historical Trend")
                    chart_df = history_df.set_index("Date")
                    st.line_chart(chart_df["Exchange Rate"])
                    st.dataframe(history_df, use_container_width=True, hide_index=True)

                    csv_data = history_df.to_csv(index=False).encode("utf-8")
                    st.download_button(
                        "⬇️ Download Historical Data (CSV)",
                        data=csv_data,
                        file_name=f"{base_code}_{quote_code}_historical_rates.csv",
                        mime="text/csv"
                    )
                    st.caption("Historical reference rates are provided by the Frankfurter API. They are not live trading prices.")
            except requests.RequestException as e:
                st.error(f"Could not retrieve historical rates: {e}")
            except Exception as e:
                st.error(f"Historical analysis failed: {e}")


# =================================
# FOOTER
# =================================

st.divider()

st.caption(
    "Powered by LangChain, Groq AI, Frankfurter API and Python. "
    "Educational project."
)
