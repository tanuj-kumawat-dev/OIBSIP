# Real-Time Weather Application

A modular Python application that fetches real-time weather information and multi-day forecasts using the OpenWeatherMap API. Includes both CLI (Beginner) and Tkinter Graphical UI (Advanced) modes.

## Features

### Beginner (CLI)
- Accepts city name or ZIP code input with input validation.
- Displays current temperature in both °C and °F, humidity %, weather condition description, and wind speed.
- Gracefully handles missing cities, network timeouts, and invalid API keys.

### Advanced (GUI)
- Clean Graphical User Interface built with Tkinter and Pillow (`PIL`).
- Weather status graphics dynamically downloaded from OpenWeatherMap.
- Hourly forecast panel (6-hour window) and 5-Day forecast panel.
- Unit conversion toggle (°C / °F).
- Automatic location detection via IP address using `ipinfo.io`.
- In-window error messages (no terminal error printing).
