import json
import os
from datetime import datetime

import requests

DATA_FILE = "data.json"

WEATHER_API_URL = "https://wttr.in/{city}?format=j1"
CURRENCY_API_URL = "https://open.er-api.com/v6/latest/{base}"

REQUEST_TIMEOUT = 10

last_fetched_data = None


def weather():
    """Ask the user for a city, fetch current weather, and display it."""
    city = input("Enter city name: ").strip()

    if not city:
        print("City name cannot be empty.\n")
        return

    try:
        response = requests.get(
            WEATHER_API_URL.format(city=city), timeout=REQUEST_TIMEOUT
        )
        response.raise_for_status()
        data = response.json()

        current = data["current_condition"][0]

        # Used the city name the user typed rather than wttr.in's
        # "nearest_area" field, which can return a nearby locality
        # (e.g. a neighborhood) instead of the city name itself.
        city_name = city.title()
        temperature = current["temp_C"]
        humidity = current["humidity"]
        wind_speed = current["windspeedKmph"]
        condition = current["weatherDesc"][0]["value"]
        fetched_at = datetime.now()

        print("\n------ Weather Report ------")
        print(f"City: {city_name}")
        print(f"Temperature: {temperature}°C")
        print(f"Humidity: {humidity}%")
        print(f"Wind Speed: {wind_speed} km/h")
        print(f"Condition: {condition}")
        print(f"Fetched At: {fetched_at.strftime('%d-%m-%Y %I:%M %p')}")
        print("----------------------------\n")

        global last_fetched_data
        last_fetched_data = {
            "type": "weather",
            "city": city_name,
            "temperature": temperature,
            "humidity": humidity,
            "wind_speed": wind_speed,
            "condition": condition,
            "time": fetched_at.strftime("%Y-%m-%d %H:%M:%S"),
        }

    except requests.exceptions.Timeout:
        print("Request timed out. Please check your internet connection and try again.\n")
    except requests.exceptions.ConnectionError:
        print("Could not connect to the weather service. Please check your internet connection.\n")
    except requests.exceptions.HTTPError as e:
        print(f"Weather service returned an error: {e}\n")
    except (KeyError, IndexError):
        print(f"Could not find weather data for '{city}'. Please check the city name and try again.\n")
    except json.JSONDecodeError:
        print("Received an invalid response from the weather service. Please try again.\n")


def currency():
    """Ask the user for base/target currency codes and show the exchange rate."""
    base = input("Base Currency: ").strip().upper()
    target = input("Target Currency: ").strip().upper()

    if not base or not target:
        print("Currency codes cannot be empty.\n")
        return

    try:
        response = requests.get(
            CURRENCY_API_URL.format(base=base), timeout=REQUEST_TIMEOUT
        )
        response.raise_for_status()
        data = response.json()

        if data.get("result") != "success":
            print(f"Could not fetch rates for base currency '{base}'.\n")
            return

        rates = data["rates"]

        if target not in rates:
            print(f"Currency code '{target}' not found.\n")
            return

        rate = rates[target]
        fetched_at = datetime.now()

        print(f"\n1 {base} = {rate} {target}")
        print(f"Fetched At: {fetched_at.strftime('%d-%m-%Y %I:%M %p')}\n")

        global last_fetched_data
        last_fetched_data = {
            "type": "currency",
            "base": base,
            "target": target,
            "rate": rate,
            "time": fetched_at.strftime("%Y-%m-%d %H:%M:%S"),
        }

    except requests.exceptions.Timeout:
        print("Request timed out. Please check your internet connection and try again.\n")
    except requests.exceptions.ConnectionError:
        print("Could not connect to the currency service. Please check your internet connection.\n")
    except requests.exceptions.HTTPError as e:
        print(f"Currency service returned an error: {e}\n")
    except (KeyError, TypeError):
        print("Received an unexpected response from the currency service. Please try again.\n")
    except json.JSONDecodeError:
        print("Received an invalid response from the currency service. Please try again.\n")


def save_json():
    """Save the most recently fetched result (weather or currency) to data.json."""
    if last_fetched_data is None:
        print("Nothing to save yet. Fetch weather or currency data first (option 1 or 2).\n")
        return

    try:
        with open(DATA_FILE, "w") as f:
            json.dump(last_fetched_data, f, indent=4)
        print(f"Data saved successfully to {DATA_FILE}\n")
    except OSError as e:
        print(f"Could not save file: {e}\n")


def view_json():
    """Read data.json (if it exists) and display the last saved data."""
    if not os.path.exists(DATA_FILE):
        print("No saved data found. Use option 3 to save data first.\n")
        return

    try:
        with open(DATA_FILE, "r") as f:
            data = json.load(f)
    except json.JSONDecodeError:
        print("Saved data file is corrupted or empty.\n")
        return
    except OSError as e:
        print(f"Could not read file: {e}\n")
        return

    print("\n------ Last Saved Data ------")

    if data.get("type") == "weather":
        print("Type: Weather")
        print(f"City: {data.get('city')}")
        print(f"Temperature: {data.get('temperature')}°C")
        print(f"Humidity: {data.get('humidity')}%")
        print(f"Wind Speed: {data.get('wind_speed')} km/h")
        print(f"Condition: {data.get('condition')}")
    elif data.get("type") == "currency":
        print("Type: Currency")
        print(f"Base: {data.get('base')}")
        print(f"Target: {data.get('target')}")
        print(f"Rate: 1 {data.get('base')} = {data.get('rate')} {data.get('target')}")
    else:
        print("Unrecognized data type in saved file.")

    print(f"Saved Time: {data.get('time')}")
    print("------------------------------\n")


def main_menu():
    """Display the menu and route the user's choice to the right function."""
    while True:
        print("========== Data Fetcher ==========")
        print("1. Current Weather")
        print("2. Currency Exchange Rate")
        print("3. Save Result to JSON File")
        print("4. View Previous Saved Data")
        print("5. Exit")
        print("==================================")

        choice = input("Enter your choice (1-5): ").strip()

        if choice == "1":
            weather()
        elif choice == "2":
            currency()
        elif choice == "3":
            save_json()
        elif choice == "4":
            view_json()
        elif choice == "5":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number between 1 and 5.\n")


if __name__ == "__main__":
    main_menu()