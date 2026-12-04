# ResearchAI — Multi-Agent AI Research Assistant

Built a fully automated research pipeline that takes any topic and produces a structured, cited research report in minutes — without any manual searching or reading.

What it does:
Give it a topic like "Impact of AI on jobs in 2026" and it automatically runs a 4-step AI pipeline — searches the web, scrapes the top sources, writes a detailed report, and then self-critiques and scores it out of 10.

# How it works:

Search Agent uses Tavily to find the most relevant and recent web sources

Reader Agent scrapes the actual page content using a 3-strategy extraction system (Trafilatura → Readability → BeautifulSoup fallback)

Writer Chain generates a structured report with Introduction, Key Findings, Conclusion and Sources

Critic Chain independently reviews the report and gives a score with strengths and areas to improve

Tech stack: Python, LangChain, OpenRouter (NVIDIA Nemotron LLM), Tavily Search API, Trafilatura, BeautifulSoup, Streamlit

# What makes it interesting:

Multi-agent architecture where each agent has a single focused responsibility

The pipeline is fully automated — one input triggers all 4 agents in sequence

Real-time progress tracking in the UI showing which agent is running

Report can be downloaded as Markdown or TXT

Deployed on Render

This framing works well for a portfolio because it leads with what it does, explains how it works technically, and highlights the architecture decisions — which is what interviewers and clients actually care about.
