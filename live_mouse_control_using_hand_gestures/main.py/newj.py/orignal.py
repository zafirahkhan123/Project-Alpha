import pyttsx3
import speech_recognition as sr
import datetime
import webbrowser
import os
import wikipedia
import pyjokes
import tkinter as tk
from tkinter import scrolledtext
import threading
import queue
import subprocess

# Initialize TTS engine
engine = pyttsx3.init()
tts_queue = queue.Queue()

def tts_worker():
    while True:
        message = tts_queue.get()
        if message is None:
            break
        engine.say(message)
        engine.runAndWait()
        tts_queue.task_done()

tts_thread = threading.Thread(target=tts_worker, daemon=True)
tts_thread.start()

# GUI Setup
window = tk.Tk()
window.title("ZAF - Voice Assistant")
window.geometry("720x600")
window.configure(bg="#1e1e2f")
window.resizable(False, False)

# Styles
FONT_CONV = ("Consolas", 12)
FONT_STATUS = ("Segoe UI", 10)
COLOR_BG = "#1e1e2f"
COLOR_TEXT = "#e0e0e0"
COLOR_USER = "#4ade80"
COLOR_ASSISTANT = "#60a5fa"
COLOR_SYSTEM = "#fbbf24"
COLOR_BUTTON = "#3b82f6"
COLOR_BUTTON_HOVER = "#2563eb"

# Conversation Area
conversation = scrolledtext.ScrolledText(window, wrap=tk.WORD, width=80, height=25, bg="#2c2c44",
                                         fg=COLOR_TEXT, font=FONT_CONV, bd=0, relief="flat")
conversation.pack(padx=15, pady=(15,5))
conversation.tag_config("You", foreground=COLOR_USER)
conversation.tag_config("ZAF", foreground=COLOR_ASSISTANT)
conversation.tag_config("System", foreground=COLOR_SYSTEM)
conversation.configure(state='disabled')  # make read-only

def add_message(sender, message, tag=None):
    timestamp = datetime.datetime.now().strftime("%H:%M:%S")
    conversation.configure(state='normal')
    conversation.insert(tk.END, f"[{timestamp}] {sender}: {message}\n", tag)
    conversation.see(tk.END)
    conversation.configure(state='disabled')

def speak(message):
    add_message("ZAF", message, "ZAF")
    tts_queue.put(message)

def wish():
    hour = int(datetime.datetime.now().hour)
    if hour < 12:
        speak("Good morning!")
    elif hour < 18:
        speak("Good afternoon!")
    else:
        speak("Good evening!")

# Listening indicator animation
listening_label = tk.Label(window, text="", fg=COLOR_SYSTEM, bg=COLOR_BG, font=("Segoe UI", 12, "italic"))
listening_label.pack()

def animate_listening(count=0):
    dots = "." * (count % 4)
    listening_label.config(text=f"Listening{dots}")
    window.after(500, animate_listening, count+1)

animate_listening()

# Status bar
status_var = tk.StringVar(value="Status: Idle")
status_bar = tk.Label(window, textvariable=status_var, bg="#121220", fg="#9ca3af", font=FONT_STATUS, anchor="w")
status_bar.pack(fill=tk.X, side=tk.BOTTOM)

def listen():
    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            status_var.set("Status: Listening...")
            recognizer.adjust_for_ambient_noise(source, duration=1)
            try:
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=7)
                status_var.set("Status: Recognizing...")
                command = recognizer.recognize_google(audio)
                add_message("You", command, "You")
                status_var.set("Status: Idle")
                return command.lower()
            except sr.WaitTimeoutError:
                speak("I didn't hear anything. Please speak again.")
                status_var.set("Status: Idle")
                return ""
            except sr.UnknownValueError:
                speak("Sorry, I didn't understand that.")
                status_var.set("Status: Idle")
                return ""
            except sr.RequestError:
                speak("There was an issue with the speech service.")
                status_var.set("Status: Idle")
                return ""
    except OSError:
        speak("No microphone detected. Please connect a microphone and restart.")
        status_var.set("Status: Idle")
        return ""

def perform_task(command):
    if 'hello' in command:
        speak("Hello! How can I help you today?")

    elif 'what is your name' in command:
        speak("I am ZAF, your personal assistant.")

    elif 'time' in command:
        str_time = datetime.datetime.now().strftime("%H:%M:%S")
        speak(f"The time is {str_time}")

    elif 'search youtube for' in command or 'play youtube video of' in command:
        search_query = command.replace("search youtube for", "").replace("play youtube video of", "").strip()
        if search_query:
            speak(f"Searching YouTube for {search_query}")
            webbrowser.open(f"https://www.youtube.com/results?search_query={search_query}")
        else:
            speak("Please provide something to search or play on YouTube.")

    elif 'search' in command:
        search_query = command.replace("search", "").replace("for", "").strip()
        if search_query:
            speak(f"Searching for {search_query}")
            webbrowser.open(f"https://www.google.com/search?q={search_query}")
        else:
            speak("Please provide something to search for.")

    elif 'wikipedia' in command:
        search_query = command.replace("wikipedia", "").strip()
        speak(f"Searching Wikipedia for {search_query}")
        try:
            summary = wikipedia.summary(search_query, sentences=2)
            speak(summary)
        except wikipedia.exceptions.DisambiguationError:
            speak(f"Multiple results found for {search_query}. Please be more specific.")
        except wikipedia.exceptions.PageError:
            speak(f"No results found for {search_query}.")

    elif 'joke' in command:
        speak(pyjokes.get_joke())

    elif 'open' in command:
        if 'youtube' in command:
            speak("Opening YouTube")
            webbrowser.open("https://www.youtube.com")
        elif 'google' in command:
            speak("Opening Google")
            webbrowser.open("https://www.google.com")
        elif 'notepad' in command:
            speak("Opening Notepad")
            os.system('notepad')
        elif 'calculator' in command:
            speak("Opening Calculator")
            subprocess.Popen('calc')
        elif 'command prompt' in command:
            speak("Opening Command Prompt")
            subprocess.Popen('cmd')
        elif 'paint' in command:
            speak("Opening Paint")
            subprocess.Popen('mspaint')
        else:
            speak("Sorry, I can't find that application.")

    elif 'exit' in command or 'bye' in command:
        speak("Goodbye! Have a great day!")
        window.quit()

def run_assistant():
    wish()
    while True:
        command = listen()
        if command.strip():
            perform_task(command)

def start_thread():
    threading.Thread(target=run_assistant, daemon=True).start()

# Start button with hover effect
def on_enter(e):
    start_button.config(bg=COLOR_BUTTON_HOVER)
def on_leave(e):
    start_button.config(bg=COLOR_BUTTON)

start_button = tk.Button(window, text="Start Assistant", command=start_thread,
                         bg=COLOR_BUTTON, fg="white",
                         font=("Segoe UI", 14, "bold"), bd=0, relief="flat",
                         padx=15, pady=8, cursor="hand2")
start_button.pack(pady=10)

start_button.bind("<Enter>", on_enter)
start_button.bind("<Leave>", on_leave)

window.mainloop()

# Shutdown TTS thread gracefully
tts_queue.put(None)
tts_thread.join()
