# D:\OASIS\Weather-App\main.py
import sys
from weather_api import fetch_weather
from gui import run_gui


def run_cli():
    print("\n--- Weather App (CLI Mode) ---")
    while True:
        query = input("\nEnter City Name or PIN code (or 'exit' to quit): ").strip()
        if query.lower() in ["exit", "quit", "q"]:
            print("Exiting Weather App. Goodbye!")
            break

        result = fetch_weather(query)
        if result.get("success"):
            print(f"\nLocation    : {result['city']}, {result['country']}")
            print(f"Temperature : {result['temp']}°C (Feels like {result['feels_like']}°C)")
            print(f"Condition   : {result['description']}")
            print(f"Humidity    : {result['humidity']}%")
            print(f"Wind Speed  : {result['wind_speed']} m/s")
        else:
            print(f"Error: {result.get('error')}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--cli":
        run_cli()
    else:
        run_gui()