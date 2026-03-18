# AI Pizza Delivery

A Python-based pizza ordering assistant with both text and voice interfaces. The project uses OpenAI to generate a natural-language confirmation summary for each order, validates selections against a local JSON menu, and saves the final order to a JSON file.

## Features

- Text-based pizza ordering flow in the terminal
- Voice-based ordering using speech recognition and optional text-to-speech
- Menu-driven validation for pizzas, toppings, and extras
- OpenAI-generated order confirmation summary
- Final order export to `final_order.json`
- Included report, flowchart, and demo recording

## Project Files

- `ai_pizza_agent.py` - main text-based ordering assistant
- `voice_pizza_agent.py` - voice-enabled ordering assistant
- `main.py` - simple script that prints the menu
- `menu.json` - available pizzas, toppings, and extras
- `sample_order.json` - example order payload
- `final_order.json` - saved output from a completed order
- `packages.py` - minimal dependency check for the OpenAI package
- `Report_AI_pizza_delivery.docx` / `Report_AI_pizza_delivery.pdf` - project report
- `Pizza_convo_flowchart.png` - conversation flow diagram
- `Screen Recording 2025-08-03 at 7.25.38 PM.mov` - demo recording

## Tech Stack

- Python
- OpenAI API
- `python-dotenv`
- `SpeechRecognition`
- `pyttsx3`
- JSON for menu and order storage

## How It Works

1. The application loads menu data from `menu.json`.
2. The user places an order through either the text or voice interface.
3. Inputs are validated against the menu.
4. The order is sent to OpenAI for a short confirmation summary.
5. If the user confirms, the order is saved to `final_order.json`.

## Setup

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd AI_Pizza_Delivery
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install openai python-dotenv SpeechRecognition pyttsx3 pyaudio
```

Note: `pyaudio` may require additional system-level installation steps depending on your OS.

### 4. Add environment variables

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_api_key_here
```

## Run the Project

### Text interface

```bash
python ai_pizza_agent.py
```

### Voice interface

```bash
python voice_pizza_agent.py
```

### Menu preview

```bash
python main.py
```

## Example Order Format

```json
{
  "name": "John",
  "pizza": "Veggie",
  "toppings": ["Mushrooms", "Extra Cheese"],
  "extras": ["Coke"],
  "specialRequests": "no onions, halal",
  "address": "123 Example Street, Berlin"
}
```

## Notes

- The current implementation stores menu items in a simple JSON structure.
- The OpenAI call is used for order summarization, not for menu validation.
- The voice version depends on microphone access and local audio support.
- `final_order.json` is overwritten each time a new order is confirmed.

## Future Improvements

- Add pricing and total cost calculation
- Support multiple pizzas per order
- Add better conversational corrections and edit flows
- Export orders to a database or delivery backend
- Add a `requirements.txt` file and automated tests

## Authors

- Kaustubh Salunke
