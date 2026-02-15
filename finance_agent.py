import streamlit as st
import requests
import yfinance as yf
from groq import Groq

# Read API keys from Streamlit secrets
GROQ_API_KEY = st.secrets["GROQ_API_KEY"]
EXCHANGE_API_KEY = st.secrets["EXCHANGE_API_KEY"]

# Initialize Groq client
client = Groq(api_key=GROQ_API_KEY)

st.set_page_config(page_title="Country Finance Agent", layout="centered")
st.title("Country Finance Agent")

st.write("Get currency, exchange rates, and stock market details.")

country = st.text_input("Enter country:")

# Currency mapping
country_currency = {
    "india": "INR",
    "japan": "JPY",
    "united states": "USD",
    "usa": "USD",
    "uk": "GBP",
    "united kingdom": "GBP",
    "china": "CNY",
    "south korea": "KRW"
}

# Stock index mapping
stock_indices = {
    "india": ("^BSESN", "BSE Sensex", "BSE, Mumbai"),
    "japan": ("^N225", "Nikkei 225", "Tokyo Stock Exchange"),
    "usa": ("^GSPC", "S&P 500", "NYSE, New York"),
    "uk": ("^FTSE", "FTSE 100", "London Stock Exchange"),
    "china": ("000001.SS", "SSE Composite", "Shanghai Stock Exchange"),
    "south korea": ("^KS11", "KOSPI", "Korea Exchange, Seoul")
}

if st.button("Get Details") and country:

    c = country.lower().strip()

    # ---------------- Currency ----------------
    currency = country_currency.get(c, "Unknown")
    st.subheader("Official Currency")
    st.write(currency)

    # ---------------- Exchange Rates ----------------
    if currency != "Unknown":
        url = f"https://v6.exchangerate-api.com/v6/{EXCHANGE_API_KEY}/latest/{currency}"
        data = requests.get(url).json()

        if "conversion_rates" in data:
            rates = data["conversion_rates"]
            st.subheader(f"Exchange Rates (1 {currency})")
            st.write("USD:", rates.get("USD"))
            st.write("INR:", rates.get("INR"))
            st.write("GBP:", rates.get("GBP"))
            st.write("EUR:", rates.get("EUR"))
        else:
            st.write("Exchange rate data not available")
    else:
        st.write("Currency not found for this country")

    # ---------------- Stock Index ----------------
    if c in stock_indices:
        ticker, index_name, exchange = stock_indices[c]

        try:
            index = yf.Ticker(ticker)
            value = index.history(period="1d")["Close"].iloc[-1]

            st.subheader("Stock Exchange & Index")
            st.write("Exchange:", exchange)
            st.write("Index:", index_name)
            st.write("Current Value:", round(value, 2))

            # Google Maps link
            maps_link = f"https://www.google.com/maps/search/{exchange.replace(' ', '+')}"
            st.subheader("Stock Exchange Location")
            st.write(maps_link)

        except:
            st.write("Index data not available")
    else:
        st.write("Stock exchange data not available for this country")

    # ---------------- AI Summary using Groq ----------------
    prompt = f"""
    Give a short summary about the financial system of {country},
    its currency importance, and its stock market.
    """

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
        )

        st.subheader("AI Summary")
        st.write(response.choices[0].message.content)

    except Exception as e:
        st.write("AI summary unavailable:", str(e))