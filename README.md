# Transformation Dependency Intelligence

## Overview

Transformation Dependency Intelligence is a Streamlit application for analyzing a fictional digital transformation portfolio.

It helps a transformation manager understand:

- initiative dependencies
- possible conflicts
- recommended sequencing
- delivery risks
- shared-resource collisions
- potential bottlenecks
- the impact of adding a new initiative

The project includes an offline deterministic analysis so the demo can run without an API key. When an OpenAI API key is configured, the same portfolio can also be analyzed by an OpenAI model.

## Why this design

The core dependency data is structured instead of hidden inside prompts. This makes the application easier to explain, test, and update during an interview.

The live-test workflow lets an evaluator add a new initiative and immediately recalculate the portfolio landscape.

## Technology

- Python
- Streamlit
- NetworkX
- OpenAI API (optional)
- python-dotenv
- JSON data

## Setup

### 1. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Install packages

```powershell
pip install -r requirements.txt
```

### 3. Optional: configure OpenAI

Copy `.env.example` to `.env` and add your own API key.

```text
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-5.6-luna
```

Never commit `.env` to GitHub.

### 4. Run

```powershell
streamlit run app.py
```

The browser will open the local Streamlit application.

## Live evaluator test

1. Open the **Portfolio** tab.
2. Show the six starting initiatives.
3. Explain the dependency network.
4. Open **Analysis** and run the analysis.
5. Open **Add Initiative**.
6. Add:
   - Name: `AI Fraud Detection`
   - Description: `Detect suspicious customer transactions using customer and transaction data.`
   - Resources: `Data Scientists, Backend Engineers`
   - Dependencies: `Customer Data Platform`, `Digital Commerce Channel`
7. Click **Add & Analyze Impact**.
8. Return to the analysis and explain how the additional initiative changes resource pressure and dependency concentration.

## Interview explanation

The application combines structured portfolio data, graph analysis, and optional LLM reasoning.

The graph layer provides a consistent representation of dependencies and resource overlaps. The AI layer turns that information into management-friendly explanations.

A key feature is that initiatives are not fixed in the interface: a new initiative can be entered during the demo, saved, connected to existing initiatives, and included in the next analysis.

## Notes on originality

The project content, fictional company scenario, initiative descriptions, UI wording, and implementation were created specifically for this assignment workflow. Before submitting, customize the company name, screenshots, and a few examples to match your own presentation style and understanding.
