import json
import urllib.parse
import urllib.request

# Exact coordinates for Xinyu, Jiangxi, China
XINYU_COORDS = {"latitude": 27.8178, "longitude": 114.9167}


def load_weather_data(filename="weather_data.json"):
    """Loads local JSON weather data with error handling."""
    try:
        with open(filename, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        print(f"Warning: '{filename}' not found. Local backup is empty.")
        return []
    except json.JSONDecodeError:
        print(f"Warning: '{filename}' is invalid JSON.")
        return []


def fetch_live_weather(city_name="Xinyu"):
    """
    Connects to Open-Meteo Live Weather API (no API key needed).
    Defaults to Xinyu, Jiangxi, China.
    """
    try:
        query = city_name.strip()
        if not query or query.lower() in ("xinyu", "xinyu, china", "新余"):
            lat = XINYU_COORDS["latitude"]
            lon = XINYU_COORDS["longitude"]
            resolved_name = "Xinyu, Jiangxi, China"
        else:
            geo_url = (
                "https://geocoding-api.open-meteo.com/v1/search?name="
                + urllib.parse.quote(query)
                + "&count=1&language=en&format=json"
            )
            with urllib.request.urlopen(geo_url, timeout=8) as resp:
                geo_data = json.loads(resp.read().decode("utf-8"))

            results = geo_data.get("results") or []
            if not results:
                return None

            place = results[0]
            lat = place["latitude"]
            lon = place["longitude"]
            admin = place.get("admin1", "")
            country = place.get("country", "")
            resolved_name = ", ".join(p for p in [place["name"], admin, country] if p)

        weather_url = (
            f"https://api.open-meteo.com/v1/forecast"
            f"?latitude={lat}&longitude={lon}"
            f"&current=temperature_2m,relative_humidity_2m,wind_speed_10m,rain,weather_code"
            f"&timezone=Asia%2FShanghai"
        )

        with urllib.request.urlopen(weather_url, timeout=8) as resp:
            payload = json.loads(resp.read().decode("utf-8"))

        current = payload.get("current", {})
        code = current.get("weather_code", 0)
        rain_mm = current.get("rain", 0.0)

        if rain_mm > 0 or code in (51, 53, 55, 61, 63, 65, 80, 81, 82, 95, 96, 99):
            condition = "Rainy"
        elif code in (1, 2, 3, 45, 48):
            condition = "Cloudy"
        else:
            condition = "Sunny"

        return {
            "city": resolved_name,
            "day": "Live Now",
            "temperature_c": float(current["temperature_2m"]),
            "humidity_percent": float(current["relative_humidity_2m"]),
            "wind_speed_kmh": float(current["wind_speed_10m"]),
            "condition": condition,
            "source": "Live Open-Meteo API",
        }
    except Exception as exc:
        print(f"\n[Info] Could not reach live API ({exc}). Using local JSON file instead.")
        return None


def analyze_laundry_conditions(temp, humidity, wind_speed, condition):
    """
    Unique Feature: Advises whether to wash clothes and estimates
    how quickly they will dry outdoors.
    """
    if "rain" in condition.lower():
        return (
            "BAD TIME TO WASH! It is raining. Clothes will get wet and will not dry outside.",
            "Estimated Drying Time: Do not dry outdoors.",
        )

    drying_score = (temp * 1.5) + (wind_speed * 0.8) - (humidity * 0.7)

    if drying_score >= 35:
        advice = "EXCELLENT TIME TO WASH! Warm temperature and low humidity."
        dry_time = "Estimated Drying Time: Fast (1.5 to 2.5 hours)."
    elif drying_score >= 18:
        advice = "GOOD TIME TO WASH! Decent weather for outdoor drying."
        dry_time = "Estimated Drying Time: Moderate (3 to 5 hours)."
    else:
        advice = "POOR TIME TO WASH! High humidity or cold air."
        dry_time = "Estimated Drying Time: Very Slow (6+ hours, dry indoors)."

    return advice, dry_time


def show_statistics(data):
    """Displays overall statistics from weather_data.json."""
    if not data:
        print("\nNo local JSON records available.\n")
        return

    temps = [item["temperature_c"] for item in data]
    humidities = [item["humidity_percent"] for item in data]

    print("\n--- LOCAL WEATHER DATASET STATISTICS ---")
    print(f"Total Records      : {len(data)}")
    print(f"Average Temp       : {sum(temps) / len(temps):.1f}°C")
    print(f"Highest Temp       : {max(temps)}°C")
    print(f"Lowest Temp        : {min(temps)}°C")
    print(f"Average Humidity   : {sum(humidities) / len(humidities):.1f}%")
    print("----------------------------------------\n")


def check_laundry_forecast(fallback_data):
    """Fetches live weather for Xinyu (or any city) and shows laundry advice."""
    city_input = input("Enter city name (press Enter for Xinyu, Jiangxi): ").strip()
    target_city = city_input if city_input else "Xinyu"

    live = fetch_live_weather(target_city)
    if live:
        advice, dry_time = analyze_laundry_conditions(
            live["temperature_c"],
            live["humidity_percent"],
            live["wind_speed_kmh"],
            live["condition"],
        )
        print(f"\n=== {live['city']} ({live['source']}) ===")
        print(f"Weather   : {live['condition']}")
        print(
            f"Temp      : {live['temperature_c']}°C | "
            f"Humidity: {live['humidity_percent']}% | "
            f"Wind: {live['wind_speed_kmh']} km/h"
        )
        print(f"-> Advice : {advice}")
        print(f"-> {dry_time}")
        print("================================================\n")
        return

    matches = [r for r in fallback_data if target_city.lower() in r["city"].lower()]
    if not matches:
        print(f"\nNo weather records found for '{target_city}'.\n")
        return

    for record in matches:
        advice, dry_time = analyze_laundry_conditions(
            record["temperature_c"],
            record["humidity_percent"],
            record["wind_speed_kmh"],
            record["condition"],
        )
        print(f"\n=== {record['city']} - {record['day']} (Local JSON Backup) ===")
        print(
            f"Temp: {record['temperature_c']}°C | Humidity: {record['humidity_percent']}% | "
            f"Wind: {record['wind_speed_kmh']} km/h | Weather: {record['condition']}"
        )
        print(f"-> Advice : {advice}")
        print(f"-> {dry_time}")
        print("========================================================\n")


def add_new_record(data, filename="weather_data.json"):
    """Adds a new weather record to weather_data.json."""
    print("\n--- Add New Weather Record ---")
    try:
        city = input("City Name (e.g., Xinyu): ").strip() or "Xinyu"
        day = input("Day (e.g., Wednesday): ").strip() or "Wednesday"
        temp = float(input("Temperature (°C): "))
        humidity = float(input("Humidity (%): "))
        wind = float(input("Wind Speed (km/h): "))
        condition = input("Condition (Sunny / Cloudy / Rainy): ").strip() or "Sunny"

        data.append(
            {
                "city": city,
                "day": day,
                "temperature_c": temp,
                "humidity_percent": humidity,
                "wind_speed_kmh": wind,
                "condition": condition,
            }
        )

        with open(filename, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)
        print("Record saved to weather_data.json!\n")
    except ValueError:
        print("Invalid input! Temperature, humidity, and wind speed must be numbers.\n")


def run_tests():
    """Runs 3 automated assert tests to verify the program."""
    print("\nRunning 3 Automated Test Cases...")

    # Test 1: Rainy day warning
    advice1, _ = analyze_laundry_conditions(24, 85, 10, "Rainy")
    assert "BAD TIME TO WASH" in advice1, "Test 1 failed"
    print("[PASS] Test 1: Rainy day warning works.")

    # Test 2: Hot, dry, sunny day -> Fast drying
    advice2, dry2 = analyze_laundry_conditions(35, 25, 20, "Sunny")
    assert "EXCELLENT TIME TO WASH" in advice2 and "Fast" in dry2, "Test 2 failed"
    print("[PASS] Test 2: Fast drying calculation works.")

    # Test 3: Cold, humid day -> Slow drying
    advice3, dry3 = analyze_laundry_conditions(14, 88, 5, "Cloudy")
    assert "POOR TIME TO WASH" in advice3 and "Very Slow" in dry3, "Test 3 failed"
    print("[PASS] Test 3: Poor/humid weather detection works.")

    print("All 3 tests passed successfully!\n")


def main():
    weather_data = load_weather_data()

    while True:
        print("==================================================")
        print("  XINYU SMART WEATHER & LAUNDRY DRYING ADVISOR    ")
        print("==================================================")
        print("1. Check Live Weather & Laundry Advice (Xinyu API)")
        print("2. View Local JSON Weather Statistics")
        print("3. Add New Weather Record to JSON")
        print("4. Run 3 Automated Test Cases")
        print("5. Exit")
        choice = input("Select an option (1-5): ").strip()

        if choice == "1":
            check_laundry_forecast(weather_data)
        elif choice == "2":
            show_statistics(weather_data)
        elif choice == "3":
            add_new_record(weather_data)
        elif choice == "4":
            run_tests()
        elif choice == "5":
            print("Goodbye!")
            break
        else:
            print("Invalid option. Please enter 1, 2, 3, 4, or 5.\n")


if __name__ == "__main__":
    main()