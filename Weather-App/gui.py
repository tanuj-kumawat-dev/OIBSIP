# D:\OASIS\Weather-App\gui.py
import tkinter as tk
from tkinter import messagebox
from weather_api import fetch_weather


class WeatherGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather App")
        self.root.geometry("380x420")
        self.root.resizable(False, False)

        # Title
        tk.Label(self.root, text="Weather App", font=("Helvetica", 18, "bold")).pack(pady=10)

        # Search Frame
        frame = tk.Frame(self.root)
        frame.pack(pady=5)

        self.entry = tk.Entry(frame, font=("Helvetica", 12), width=20)
        self.entry.pack(side=tk.LEFT, padx=5, ipady=3)  # Fixed: padx instead of px
        self.entry.focus()

        self.btn_search = tk.Button(
            frame, text="Search", font=("Helvetica", 10, "bold"), command=self.get_weather
        )
        self.btn_search.pack(side=tk.LEFT, padx=5)  # Fixed: padx instead of px

        self.entry.bind("<Return>", lambda event: self.get_weather())

        # Weather Display Labels
        self.lbl_status = tk.Label(self.root, text="", font=("Helvetica", 10))
        self.lbl_status.pack(pady=5)

        self.lbl_city = tk.Label(self.root, text="", font=("Helvetica", 16, "bold"))
        self.lbl_city.pack(pady=5)

        self.lbl_temp = tk.Label(self.root, text="", font=("Helvetica", 28, "bold"))
        self.lbl_temp.pack(pady=5)

        self.lbl_desc = tk.Label(self.root, text="", font=("Helvetica", 12, "italic"))
        self.lbl_desc.pack(pady=5)

        self.lbl_details = tk.Label(self.root, text="", font=("Helvetica", 10))
        self.lbl_details.pack(pady=10)

    def get_weather(self):
        query = self.entry.get().strip()
        if not query:
            messagebox.showwarning("Input Error", "Please enter a city or PIN code.")
            return

        self.lbl_status.config(text="Fetching data...", fg="blue")
        self.root.update()

        result = fetch_weather(query)

        if result.get("success"):
            self.lbl_status.config(text="")
            self.lbl_city.config(text=f"{result['city']}, {result['country']}")
            self.lbl_temp.config(text=f"{result['temp']}°C")
            self.lbl_desc.config(text=result['description'])
            self.lbl_details.config(
                text=f"Feels Like: {result['feels_like']}°C  |  Humidity: {result['humidity']}%\nWind: {result['wind_speed']} m/s"
            )
        else:
            self.lbl_status.config(text=result.get("error"), fg="red")
            self.lbl_city.config(text="")
            self.lbl_temp.config(text="")
            self.lbl_desc.config(text="")
            self.lbl_details.config(text="")


def run_gui():
    root = tk.Tk()
    app = WeatherGUI(root)
    root.mainloop()


if __name__ == "__main__":
    run_gui()