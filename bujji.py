from tkinter import *
import pyttsx3
import speech_recognition as sr
import os
import webbrowser
import datetime
import subprocess
import logging
import time
import requests
from bs4 import BeautifulSoup

logging.basicConfig(
    filename="bujji.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

engine = pyttsx3.init("sapi5")
voices = engine.getProperty("voices")
engine.setProperty(
    "voice", voices[1].id
)  # Change to a more sophisticated voice if available


def speak(text):
    engine.say(text)
    engine.runAndWait()


def take_command():
    recognizer = sr.Recognizer()

    try:
        with sr.Microphone() as source:
            print("Listening...")
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)

        query = recognizer.recognize_google(audio).lower()
        print(f"You said: {query}")

        if "siri" in query:
            speak("Yes boss")

            command = query.replace("hey siri", "").replace("siri", "").strip()
            if len(command) > 2:
                print("Command:", command)
                return command

            with sr.Microphone() as source:
                print("Listening for command...")
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)

            command = recognizer.recognize_google(audio).lower()
            print("Command:", command)
            return command
        return query

    except Exception as e:
        return ""


def listen():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        audio = recognizer.listen(source)

    try:
        query = recognizer.recognize_google(audio).lower()
        print(f"You said: {query}")
        return query
    except:
        return ""


def wish():
    hour = int(datetime.datetime.now().hour)
    if hour < 12:
        greet = "Good morning"
    elif 12 <= hour < 18:
        greet = "Good afternoon"
    else:
        greet = "Good evening"

    speak(f"Hi boss, {greet}. How are you today? What can I help you with today?")


def turn_on_wifi():
    try:
        if os.name == "nt":
            subprocess.run(
                ["netsh", "interface", "set", "interface", "Wi-Fi", "admin=enable"],
                check=True,
            )
        elif os.name == "posix":
            subprocess.run(["nmcli", "radio", "wifi", "on"], check=True)
        speak("Wi-Fi has been turned on.")
    except Exception as e:
        speak("An error occurred while trying to turn on Wi-Fi.")
        logging.error(f"Error turning on Wi-Fi: {e}")


def search_information(query):
    search_query = "+".join(query.split())
    url = f"https://www.google.com/search?q={search_query}"

    webbrowser.open(url)
    speak("Searching for information. Please wait while I gather details.")

    response = requests.get(url)
    soup = BeautifulSoup(response.text, "html.parser")

    result_text = soup.get_text()[:2000]

    speak(f"I have found some information. Please check your browser.")


def execute_command(command):
    try:
        command = command.lower().strip()
        print("FINAL COMMAND:", command)

        if any(word in command for word in ["hi", "hello"]):
            speak("Hi boss")

        elif any(word in command for word in ["notepad", "note pad"]):
            os.system("notepad")
            speak("Opening Notepad")

        elif any(word in command for word in ["youtube", "video"]):
            speak("What video would you like to watch?")
            video_query = listen()
            if video_query:
                webbrowser.open(
                    f"https://www.youtube.com/results?search_query={video_query}"
                )
                speak(f"Playing {video_query}")

        elif any(word in command for word in ["chrome", "browser"]):
            speak("What should I search?")
            search_query = take_command()
            if search_query:
                webbrowser.open(f"https://www.google.com/search?q={search_query}")
                speak(f"Searching {search_query}")

        elif "wifi" in command:
            turn_on_wifi()

        elif "search" in command:
            speak("What should I search?")
            search_query = take_command()
            if search_query:
                webbrowser.open(f"https://www.google.com/search?q={search_query}")

        elif "whatsapp" in command:
            speak("Opening WhatsApp")
            webbrowser.open("https://web.whatsapp.com")

        elif any(word in command for word in ["music", "song"]):
            speak("Which song?")
            song_query = take_command()
            if song_query:
                webbrowser.open(f"https://open.spotify.com/search/{song_query}")
                speak(f"Playing {song_query}")

        elif "time" in command:
            current_time = datetime.datetime.now().strftime("%H:%M")
            speak(f"The time is {current_time}")

        elif "joke" in command:
            speak("Why don't scientists trust atoms? Because they make up everything!")

        elif "close" in command:
            subprocess.run(["taskkill", "/IM", "chrome.exe", "/F"])
            speak("Closing browser")
        elif any(word in command for word in ["exit", "stop"]):
            speak("Goodbye boss")
            return False

        elif any(word in command for word in ["chatgpt", "open chat gpt", "chat gpt"]):
            speak("Opening ChatGPT")
            webbrowser.open("https://chat.openai.com")
        else:
            speak("Sorry boss, I didn't understand. Please try again.")
            print("NOT MATCHED:", command)

    except Exception as e:
        speak("Something went wrong")

    return True


def start_voice_assistant():
    wish()
    while True:
        query = take_command()

        if query == "":
            continue

        if not execute_command(query):
            break

        time.sleep(1)


scr = Tk()
scr.geometry("900x600")
scr.title("Voice Detector")


bg_image = PhotoImage(file="bujji.png")
background_label = Label(scr, image=bg_image)
background_label.place(x=1, y=1, relwidth=1, relheight=1)
scr.configure(background="black")

L1 = Label(
    scr, text="Voice Detector", font=("arial", 40, "bold"), fg="black", bg="sky blue"
).place(x=300, y=30)
L2 = Label(
    scr, text="Voice Assistant as siri", font=("arial", 20), fg="black", bg="sky blue"
).place(x=320, y=110)


insert = Button(
    scr,
    text="Start",
    font=("bold", 20),
    fg="blue",
    bg="white",
    width=10,
    command=start_voice_assistant,
).place(x=600, y=200)

scr.mainloop()
