"""
ai_pizza_agent.py
=================
CLI pizza‑ordering assistant.

Features
--------
• Validates choices against menu.json
• Loops on invalid input
• Summarises order with GPT‑4 (OpenAI SDK ≥1.0)
• Saves the final order to final_order.json
• Uses .env to keep the API key private
"""

from __future__ import annotations
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI                       # new SDK

# --------------------------------------------------------------------------- #
# 0.  CONFIG & DATA
# --------------------------------------------------------------------------- #
BASE_DIR = Path(__file__).resolve().parent
MENU_FILE = BASE_DIR / "menu.json"
ORDER_FILE = BASE_DIR / "final_order.json"

load_dotenv()                                   # reads .env
client = OpenAI()                               # api‑key is read automatically

# Load the menu once
with MENU_FILE.open("r", encoding="utf‑8") as f:
    MENU: dict[str, list[str]] = json.load(f)


# --------------------------------------------------------------------------- 
# 1.  HELPER FUNCTIONS
# --------------------------------------------------------------------------- 
def ask_valid_input(prompt: str, options: list[str]) -> str:
    opts_lc = [o.lower() for o in options]
    while True:
        ans = input(prompt).strip()
        if ans.lower() in opts_lc:
            return options[opts_lc.index(ans.lower())]   # return canonical case
        print(f"❌  '{ans}' is not on the menu. Choose one of: {', '.join(options)}")


def ask_multi_valid(prompt: str, options: list[str]) -> list[str]:
    opts_lc = [o.lower() for o in options]
    while True:
        ans = input(prompt + " (comma‑separated, ENTER for none): ").strip()
        if not ans:
            return []
        chosen = [x.strip() for x in ans.split(",") if x.strip()]
        bad = [x for x in chosen if x.lower() not in opts_lc]
        if not bad:
            # return each with the original menu capitalisation
            return [options[opts_lc.index(x.lower())] for x in chosen]
        print(f"❌  Invalid options: {', '.join(bad)} — try again.")


def ask_nonempty(prompt: str) -> str:
    while True:
        ans = input(prompt).strip()
        if ans:
            return ans
        print("❌  This field can’t be empty.")


def yes_no(prompt: str) -> bool:
    while True:
        ans = input(prompt + " (y/n): ").strip().lower()
        if ans in ("y", "yes"):
            return True
        if ans in ("n", "no"):
            return False
        print("Please reply with 'y' or 'n'.")


def gpt_summary(order: dict) -> str:
    """
    Ask GPT‑4 to summarise / confirm the order.
    """
    messages = [
        {"role": "system",
         "content": "You are a friendly assistant at an AI pizza restaurant."},
        {"role": "user",
         "content": (
             "Summarise the following order in 2‑3 sentences "
             "and confirm that everything looks correct:\n\n"
             f"{json.dumps(order, indent=2)}"
         )},
    ]
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        temperature=0.4,
    )
    return resp.choices[0].message.content.strip()


# --------------------------------------------------------------------------- #
# 2.  MAIN CONVERSATION LOOP
# --------------------------------------------------------------------------- #
def run_cli() -> None:
    print("👋  Welcome to **AI Pizza**!")
    print("--------------------------------------------------")
    print("🍕  Pizzas :", ", ".join(MENU["pizzas"]))
    print("🧀  Toppings:", ", ".join(MENU["toppings"]))
    print("🥤  Extras  :", ", ".join(MENU["extras"]))
    print("--------------------------------------------------\n")

    while True:
        order: dict[str, object] = {}

        order["name"]            = ask_nonempty("👤  Your name: ")
        order["pizza"]           = ask_valid_input("🍕  Which pizza? ", MENU["pizzas"])
        order["toppings"]        = ask_multi_valid("🧀  Toppings", MENU["toppings"])
        order["extras"]          = ask_multi_valid("🥤  Extras", MENU["extras"])
        order["specialRequests"] = input("📋  Special requests (ENTER for none): ").strip()
        order["address"]         = ask_nonempty("📍  Delivery address: ")

        print("\n🧠  Generating summary with GPT‑4 ...")
        print("--------------------------------------------------")
        print(gpt_summary(order))
        print("--------------------------------------------------")

        if yes_no("✅  Is everything correct?"):
            with ORDER_FILE.open("w", encoding="utf‑8") as f:
                json.dump(order, f, indent=2, ensure_ascii=False)
            print(f"\n📦  Order saved to {ORDER_FILE}.  Thank you!\n")
            break
        print("\n🔁  Let’s start over …\n")


if __name__ == "__main__":
    try:
        run_cli()
    except KeyboardInterrupt:
        print("\n👋  Bye!")
