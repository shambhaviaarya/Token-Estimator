# Token Cost Estimator

A small tool that estimates how many tokens a piece of text uses and what it would cost to send it to OpenAI models before you make an API call. It compares `gpt-4o-mini` and `gpt-4o` side by side.

It includes a Jupyter notebook that walks through each step, and a Flask web app that puts the same logic behind a browser interface.

## Features

- Counts tokens exactly for OpenAI models using `tiktoken`
- Estimates input cost and output cost per model, using a price table
- Compares all models in one table
- Loads text from a `.txt` file or accepts pasted text
- Validates inputs (empty text, unknown model, negative output tokens)

## Project structure

```
token_estimator/
├── estimator.py          # Core logic: token counting and cost calculation
├── app.py                # Flask web app
├── token_estimator.ipynb # Step-by-step notebook version
├── templates/index.html  # Web page
├── static/app.css        # Styles
├── static/app.js         # Browser behaviour
└── sample_prompt.txt     # Example text to try
```

## Setup

Requires Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install flask openai tiktoken python-dotenv
```

Create a `.env` file in the project root if you want to use the OpenAI key later. The estimator itself does not call the API, so the key is not needed to run it. Never commit `.env`.

```
OPENAI_API_KEY=your-key-here
```

## Run the web app

```bash
python app.py
```

Open http://127.0.0.1:5000 in your browser. The server runs only on your computer.

## Run the notebook

Open `token_estimator.ipynb` in Cursor or Jupyter, select the `.venv` kernel, and run the cells from top to bottom.

## Example

Input text: `I want to build a token estimator using tiktoken.`

| Model       | Input tokens | Expected output | Estimated total |
|-------------|-------------:|----------------:|----------------:|
| gpt-4o-mini | 12           | 150             | $0.000092       |
| gpt-4o      | 12           | 150             | $0.001530       |

## Notes

- Prices are stored in `estimator.py` and may be out of date. Check OpenAI's pricing page before relying on a dollar figure.
- Output cost is an estimate, because the real reply length is unknown before the call.
- Reasoning models also bill hidden reasoning tokens, so their real cost can be higher than the estimate.

## What I learned

- How tokens, not characters, determine API cost
- Why output tokens cost more than input tokens
- How to keep API keys out of source control with `.env` and `.gitignore`
- How to separate core logic from the interface, so the same code powers a notebook and a web app

## Next steps

- Compare the estimate with the real `usage` field from an actual API call
- Add Claude and Gemini token counting
- Save comparison results to a CSV file