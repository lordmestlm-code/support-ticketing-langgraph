# Support Ticketing System with LangGraph

A customer support ticketing workflow built using LangGraph's StateGraph. This system processes tickets through a multi-stage pipeline: **triage → categorize → route → resolve**.

## Overview

This project demonstrates a sophisticated workflow for handling customer support tickets using LangGraph's state machine approach. The workflow includes:

- **Triage Node**: Analyzes tickets and assigns priority (high/medium/low)
- **Categorize Node**: Classifies tickets into categories (authentication, billing, technical, feature_request, general)
- **Route Node**: Assigns tickets to appropriate teams based on category
- **Resolve/Escalate Node**: Generates resolution or escalates high-priority tickets

## Workflow Graph

```
┌─────────┐    ┌────────────┐    ┌────────┐
│ triage  │───▶│ categorize │───▶│ route  │
└─────────┘    └────────────┘    └────────┘
                                       │
                          ┌────────────┴────────────┐
                          │                         │
                          ▼                         ▼
                   ┌───────────┐            ┌───────────┐
                   │ escalate  │            │  resolve  │
                   │ (high pri)│            │ (default)│
                   └───────────┘            └───────────┘
```

## Installation

```bash
pip install -r requirements.txt
```

## Usage

Run the demo with sample tickets:

```bash
python main.py
```

## Requirements

- langgraph >= 0.2.0
- langchain-core >= 0.3.0
- langchain-openai >= 0.1.0

## License

MIT
