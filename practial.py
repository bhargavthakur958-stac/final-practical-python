
import requests
import pandas as pd
import matplotlib.pyplot as plt


# Custom Exception
class UnsupportedCurrencyError(Exception):
    pass


# Currency Converter Class
class CurrencyConverter:

    def __init__(self):
        self.url = (
            "https://api.frankfurter.app/latest"
            "?from=INR&to=USD,EUR,GBP,AED,JPY"
        )

        self.fallback_rates = {
            "USD": 0.01185,
            "EUR": 0.01092,
            "GBP": 0.00935,
            "AED": 0.04352,
            "JPY": 1.812
        }

        self.rates = {}

        self.load_rates()

    # Load latest exchange rates
    def load_rates(self):

        try:
            response = requests.get(self.url, timeout=10)
            response.raise_for_status()

            data = response.json()
            self.rates = data["rates"]

            print("Latest rates loaded from API.")

        except requests.exceptions.RequestException:
            print("API unavailable. Using fallback rates.")

            self.rates = self.fallback_rates

    # Convert INR into another currency
    def convert(self, amount, to_currency):

        if to_currency not in self.rates:
            raise UnsupportedCurrencyError(
                "Unsupported currency: " + to_currency
            )

        return amount * self.rates[to_currency]


# Create object
converter = CurrencyConverter()

# Convert Rs. 50,000
amount = 50000

print("\nCURRENCY CONVERSION TABLE")
print("--------------------------------")
print("INR Amount: Rs.", amount)
print("--------------------------------")
print("Currency       Converted Amount")

for currency in ["USD", "EUR", "GBP", "AED", "JPY"]:

    result = converter.convert(amount, currency)

    print(currency, "          ", round(result, 2))


# Test unsupported currency
print("\nTESTING UNSUPPORTED CURRENCY")

try:
    converter.convert(50000, "XYZ")

except UnsupportedCurrencyError as e:
    print("Error:", e)


# October 2026 USD to INR data
series_url = (
    "https://api.frankfurter.app/"
    "2026-10-01..2026-10-31?from=USD&to=INR"
)

# Fallback data given in the question
fallback_series = {
    "rates": {
        "2026-10-01": {"INR": 84.10},
        "2026-10-02": {"INR": 84.25},
        "2026-10-05": {"INR": 84.02},
        "2026-10-06": {"INR": 83.95},
        "2026-10-07": {"INR": 84.31}
    }
}

# Fetch historical exchange rates
try:

    response = requests.get(series_url, timeout=10)
    response.raise_for_status()

    series_data = response.json()

    print("\nHistorical data loaded from API.")

except requests.exceptions.RequestException:

    print("\nHistorical API unavailable.")
    print("Using fallback historical data.")

    series_data = fallback_series


# Create DataFrame
df = pd.DataFrame.from_dict(
    {
        date: values["INR"]
        for date, values in series_data["rates"].items()
    },
    orient="index",
    columns=["USD_to_INR"]
)

# Convert index into datetime
df.index = pd.to_datetime(df.index)

# Sort dates
df = df.sort_index()

print("\nOCTOBER 2026 EXCHANGE RATE DATA")
print(df)


# Find highest and lowest rates
highest_day = df["USD_to_INR"].idxmax()
lowest_day = df["USD_to_INR"].idxmin()

highest_rate = df["USD_to_INR"].max()
lowest_rate = df["USD_to_INR"].min()

print("\nHIGHEST USD TO INR RATE")
print("Date:", highest_day.date())
print("Rate:", highest_rate)

print("\nLOWEST USD TO INR RATE")
print("Date:", lowest_day.date())
print("Rate:", lowest_rate)


# Plot graph
plt.figure(figsize=(10, 5))

plt.plot(
    df.index,
    df["USD_to_INR"],
    marker="o",
    label="USD to INR"
)

plt.title("USD to INR Exchange Rate - October 2026")
plt.xlabel("Date")
plt.ylabel("Exchange Rate (INR)")
plt.xticks(rotation=45)
plt.grid(True)
plt.legend()

plt.tight_layout()
plt.show()
