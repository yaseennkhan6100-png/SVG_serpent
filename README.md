# Xinyu Smart Weather & Laundry Drying Advisor

## Overview
This Python console application fetches live weather data for **Xinyu, Jiangxi, China** (and other cities) using the Open-Meteo API, with a local JSON fallback (`weather_data.json`). Beyond standard weather statistics, it solves a practical daily problem: **recommending when to wash clothes and estimating outdoor drying time** based on temperature, humidity, wind speed, and rain conditions.

## Features
- **Live Weather API Integration:** Fetches real-time temperature, humidity, wind speed, and weather conditions for Xinyu without requiring an API key.
- **Smart Laundry & Drying Advisor:** Calculates a drying score to recommend whether to wash clothes and estimates drying duration.
- **Offline JSON Fallback & Statistics:** Reads `weather_data.json` to display average, max, and min temperatures and works even without internet access.
- **Automated Verification:** Includes 3 built-in `assert` test cases.

## How to Run
1. Ensure Python 3.8 or higher is installed (no third-party packages required).
2. Place `main.py`, `weather_data.json`, and `README.md` in the same folder.
3. Run the program in the terminal:
   ```bash
   python main.py

   Names of Members:
   1: Yaseen Muhammad
   2:Abid Muhammad Hammad.
   3:Khan Saqlain