import datetime
import webbrowser
import smtplib
import threading
import time
import requests
import config

def get_current_time():
    now = datetime.datetime.now()
    return f"Today is {now.strftime('%A, %B %d, %Y')} and the time is {now.strftime('%I:%M %p')}."

def web_search(query: str):
    url = f"https://www.google.com/search?q={query}"
    webbrowser.open(url)
    return f"Searching Google for {query}."

def get_weather(city: str):
    if not config.WEATHER_API_KEY or config.WEATHER_API_KEY == "YOUR_OPENWEATHERMAP_API_KEY":
        return "Weather API key is missing in config dot py."
    
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={config.WEATHER_API_KEY}&units=metric"
    try:
        res = requests.get(url, timeout=5).json()
        if res.get("cod") == 200:
            temp = round(res['main']['temp'])
            desc = res['weather'][0]['description']
            return f"The weather in {city} is currently {desc} with a temperature of {temp} degrees Celsius."
        return f"Could not find weather data for {city}."
    except Exception:
        return "Network error while fetching weather data."

def set_reminder(minutes: float, message: str, speak_callback):
    """Sets a non-blocking reminder."""
    def _timer():
        time.sleep(minutes * 60)
        speak_callback(f"Reminder Alert! {message}")

    thread = threading.Thread(target=_timer, daemon=True)
    thread.start()
    return f"Reminder set for {message} in {minutes} minute."

def send_email(recipient: str, subject: str, body: str):
    try:
        msg = f"Subject: {subject}\n\n{body}"
        server = smtplib.SMTP(config.SMTP_SERVER, config.SMTP_PORT)
        server.starttls()
        server.login(config.EMAIL_SENDER, config.EMAIL_PASSWORD)
        server.sendmail(config.EMAIL_SENDER, recipient, msg)
        server.quit()
        return "Email sent successfully."
    except Exception as e:
        return f"Failed to send email. Check credentials. Error: {e}"