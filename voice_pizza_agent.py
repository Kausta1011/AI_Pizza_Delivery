"""
voice_pizza_agent.py
====================
Speak to order pizza!

• Microphone input via speech_recognition (Google Web Speech free tier)
• Optional text‑to‑speech replies via pyttsx3 (set TTS=True)
• GPT‑4 summary identical to CLI version
"""

from __future__ import annotations
import json
import os
from pathlib import Path
import time

import speech_recognition as sr
try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False

from dotenv import load_dotenv
from openai import OpenAI

# --------------------------------------------------------------------------- #
# CONFIG
# --------------------------------------------------------------------------- #
BASE_DIR   = Path(__file__).resolve().parent
MENU_FILE  = BASE_DIR / "menu.json"
ORDER_FILE = BASE_DIR / "final_order.json"
TTS        = True and TTS_AVAILABLE          # flip to False to mute

load_dotenv()
client = OpenAI()

with MENU_FILE.open("r", encoding="utf‑8") as f:
    MENU = json.load(f)

recogniser = sr.Recognizer()
mic        = sr.Microphone()

if TTS:
    engine = pyttsx3.init()
    engine.setProperty("rate", 185)


def speak(text: str) -> None:
    print(f"📢  {text}")
    if TTS:
        engine.say(text)
        engine.runAndWait()


def listen(prompt: str) -> str:
    """
    Speak prompt, record user's voice, return the transcribed text.
    """
    speak(prompt)
    with mic as source:
        recogniser.adjust_for_ambient_noise(source)
        print("🎙️  Listening …")
        audio = recogniser.listen(source)
    try:
        result = recogniser.recognize_google(audio)
        print(f"🗣️  You said: {result}")
        return result
    except sr.UnknownValueError:
        speak("Sorry, I didn’t catch that.")
        return listen(prompt)                       # retry recursively
    except sr.RequestError as e:
        speak(f"API error: {e}")
        raise SystemExit


# Validation helpers — **same logic** as text version ----------------------- #
def normalise(x: str) -> str:
    return x.lower().strip()

def get_single(prompt: str, options: list[str]) -> str:
    opts_lc = [normalise(o) for o in options]
    while True:
        ans = listen(prompt)
        if normalise(ans) in opts_lc:
            return options[opts_lc.index(normalise(ans))]
        speak(f"{ans} isn’t on the menu. Please choose again.")

def get_multi(prompt: str, options: list[str]) -> list[str]:
    opts_lc = [normalise(o) for o in options]
    while True:
        ans = listen(prompt + "  (Say 'none' for no selection.)")
        if normalise(ans) in ("none", "no", ""):
            return []
        chosen_raw = [w.strip() for w in ans.replace(" and ", ",").split(",")]
        invalid = [w for w in chosen_raw if normalise(w) not in opts_lc]
        if not invalid:
            return [options[opts_lc.index(normalise(w))] for w in chosen_raw]
        speak(f"I heard {invalid} which aren’t valid. Try again.")


def gpt_summary(order: dict) -> str:
    messages = [
        {"role": "system",
         "content": "You are a friendly assistant at an AI pizza restaurant."},
        {"role": "user",
         "content": (
             "Summarise the following order in 2–3 sentences "
             "and confirm that everything is correct:\n\n"
             f"{json.dumps(order, indent=2)}"
         )},
    ]
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        temperature=0.4,
    )
    return resp.choices[0].message.content.strip()


def run_voice() -> None:
    speak("Welcome to AI Pizza!")
    time.sleep(0.4)

    speak("Our pizzas are: " + ", ".join(MENU["pizzas"]))
    speak("Available toppings: " + ", ".join(MENU["toppings"]))
    speak("Extras include: " + ", ".join(MENU["extras"]))

    while True:
        order = {}
        order["name"]     = listen("What is your name?")
        order["pizza"]    = get_single("Which pizza would you like?", MENU["pizzas"])
        order["toppings"] = get_multi("Any toppings?", MENU["toppings"])
        order["extras"]   = get_multi("Any extras?", MENU["extras"])
        order["specialRequests"] = listen("Any special requests? Say 'none' for no requests.")
        order["address"]  = listen("Please say your full delivery address.")

        speak("Let me confirm your order with AI.")
        summary = gpt_summary(order)
        speak("Here is the summary:")
        speak(summary)

        if normalise(listen("Is that correct?")) in ("yes", "yeah", "yep"):
            with ORDER_FILE.open("w", encoding="utf‑8") as f:
                json.dump(order, f, indent=2, ensure_ascii=False)
            speak("Great! Your order has been placed. Goodbye!")
            break
        else:
            speak("Okay, let’s start over.")


if __name__ == "__main__":
    try:
        run_voice()
    except KeyboardInterrupt:
        speak("Goodbye 👋")