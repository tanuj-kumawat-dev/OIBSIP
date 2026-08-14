import speech_recognition as sr
import pyttsx3
import config
import commands

class VoiceAssistant:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        
    def speak(self, text: str):
        """Re-initializes pyttsx3 locally on each speak to prevent thread hanging."""
        print(f"🤖 Assistant: {text}")
        try:
            engine = pyttsx3.init()
            engine.say(text)
            engine.runAndWait()
        except Exception:
            pass  # Fallback gracefully if speech engine fails

    def listen(self) -> str:
        with sr.Microphone() as source:
            print("\n🎙️ Listening...")
            self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
            try:
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=8)
                text = self.recognizer.recognize_google(audio)
                print(f"🗣️ You said: {text}")
                return text.lower()
            except sr.WaitTimeoutError:
                return ""
            except sr.UnknownValueError:
                self.speak("I did not catch that. Please repeat.")
                return ""
            except sr.RequestError:
                self.speak("Speech recognition service is offline.")
                return ""

    def process_command(self, text: str):
        if not text:
            return True

        # --- NATURAL LANGUAGE & INTENT PARSING ---
        
        # 1. Hello / Predefined Greetings
        if any(w in text for w in ["hello", "hi", "hey"]):
            self.speak("Hello! How can I assist you today?")

        # 2. Time & Date
        elif "time" in text or "date" in text:
            self.speak(commands.get_current_time())

        # 3. Weather Fetching
        elif "weather" in text:
            words = text.split()
            # Extract city name after word 'in' or 'for', default to London
            city = words[words.index("in") + 1] if "in" in words else "London"
            self.speak(commands.get_weather(city))

        # 4. Timed Reminders
        elif "remind" in text or "reminder" in text:
            self.speak(commands.set_reminder(1, "Check your work", self.speak))

        # 5. Email Command
        elif "send email" in text or "send an email" in text:
            self.speak("Sending a test email now.")
            res = commands.send_email(config.EMAIL_SENDER, "Test Subject", "Sent via Python Voice Assistant.")
            self.speak(res)

        # 6. Web Search
        elif "search" in text or "google" in text:
            query = text.replace("search", "").replace("google", "").replace("for", "").strip()
            if query:
                self.speak(commands.web_search(query))
            else:
                self.speak("What topic would you like to search for?")

        # 7. Check Custom Commands from config.py
        elif any(key in text for key in config.CUSTOM_COMMANDS):
            for key, response in config.CUSTOM_COMMANDS.items():
                if key in text:
                    self.speak(response)
                    break

        # 8. Exit Loop
        elif any(w in text for w in ["stop", "exit", "quit", "bye"]):
            self.speak("Goodbye!")
            return False

        # Fallback / General Knowledge query redirect
        else:
            self.speak(f"I found some information on '{text}'. Opening web browser.")
            commands.web_search(text)

        return True

    def run(self):
        self.speak("Voice Assistant active.")
        running = True
        while running:
            command = self.listen()
            running = self.process_command(command)

if __name__ == "__main__":
    assistant = VoiceAssistant()
    assistant.run()