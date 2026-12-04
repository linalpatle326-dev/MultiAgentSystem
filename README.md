# Research Desk: Multi-Agent Research System

A multi-agent AI system that researches any topic and produces a reviewed report. Four agents work in sequence, and a Streamlit web app lets you run it from your browser.

Built with LangChain, LangGraph, Groq and Tavily.

## How it works

```
Topic ──▶ Search agent ──▶ Reader agent ──▶ Writer chain ──▶ Critic chain ──▶ Report + feedback
```

| Step | Component | What it does |
|------|-----------|--------------|
| 1 | Search agent | Searches the web for recent, reliable information on the topic |
| 2 | Reader agent | Extracts the relevant facts and summarizes them in a structured format |
| 3 | Writer chain | Writes a full report from the search results and the summary |
| 4 | Critic chain | Reviews the report and gives feedback |

## Features

- Four-stage research pipeline with specialized agents
- Streamlit web interface with live progress cards for each agent
- Tabs for the report, critic feedback, raw search results and the reader summary
- Download the finished report as a Markdown file
- Command-line mode via `pipeline.py`

## Project structure

```
.
├── agents.py        # Search agent, reader agent, writer chain, critic chain
├── pipeline.py      # Runs the full pipeline in the terminal
├── app.py           # Streamlit web UI
├── .env             # Your API keys (not committed)
├── .env.example     # Template for the keys
└── pyproject.toml   # Dependencies (managed with uv)
```

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/linalpatle326-dev/MultiAgentSystem.git
cd MultiAgentSystem
```

### 2. Install dependencies

This project uses [uv](https://docs.astral.sh/uv/).

```bash
uv sync
```

If you are starting from a plain environment instead:

```bash
uv add streamlit
```

### 3. Add your API keys

Copy `.env.example` to `.env` and fill in your keys:

```
GROQ_API_KEY=your_groq_key_here
TAVILY_API_KEY=your_tavily_key_here
```

- Groq key: https://console.groq.com
- Tavily key: https://tavily.com

Never commit your `.env` file. It is listed in `.gitignore`.

## Usage

### Web app

```bash
uv run streamlit run app.py
```

Open http://localhost:8501, type a topic and click **Run research**.

### Terminal

```bash
uv run python pipeline.py
```

Enter a topic when prompted. Each step prints its output to the terminal.

## Tech stack

- Python
- LangChain and LangGraph for agents and chains
- Groq for the language model
- Tavily for web search
- Streamlit for the interface

## Troubleshooting

- **`streamlit` is not recognized:** run it through uv with `uv run streamlit run app.py`.
- **Research run fails immediately:** check that `GROQ_API_KEY` and `TAVILY_API_KEY` are set in `.env` and that you have an internet connection.
- **Push to GitHub is blocked for secrets:** make sure `.env` is in `.gitignore` and not tracked by git.

## License

Add a license of your choice, for example MIT.
