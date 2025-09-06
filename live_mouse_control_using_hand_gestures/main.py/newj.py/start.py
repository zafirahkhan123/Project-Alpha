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


engine=pyttsx3.init()
tts_queue=queue.Queue()
recognizer = sr.Recognizer() 

def tts_worker():
 while True:
  message=tts_queue.get()
  if message is None:
   break
  engine.say(message)
  engine.runAndWait()
  tts_queue.task_done()

tts_thread=threading.Thread(target=tts_worker)
tts_thread.start()
 
def listen():
    with sr.Microphone() as source:
        print("Adjusting for background noise...")
        recognizer.adjust_for_ambient_noise(source)
        print("Listening...")
        audio = recognizer.listen(source, timeout=5, phrase_time_limit=8)
        return audio

def recognize(audio):
    try:
        text = recognizer.recognize_google(audio)
        return text
    except sr.UnknownValueError:
        return "I couldn't understand that."
    except sr.RequestError:
        return "Network error."
  
def main():
    while True:
        try:
            audio = listen()
            text = recognize(audio)
            print("You said:", text)
            tts_queue.put(f"You said {text}")
            
            if "stop" in text.lower():
                print("Stopping...")
                tts_queue.put("Goodbye!")
            if 'hello' in command:
                speak("Hello! How can I help you today?")
                break
        except sr.WaitTimeoutError:
            print("Timeout. Listening again...")
        except KeyboardInterrupt:
            break

    tts_queue.put(None)  # Stop TTS thread

if __name__ == "__main__":
    main()


def speak(message):
    #print(message)
    tts_queue.put(message)

'''speak("hello zafirah")
speak('how r u')'''
tts_queue.join()



    

tts_queue.put(None)
tts_thread.join()
