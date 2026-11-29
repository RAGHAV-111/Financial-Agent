
# Financial Assistant (Phidata multi-agent)

Gemini, Groq or OpenAI agents — **Web Search** (DuckDuckGo) and **Finance** (yfinance) — plus a
**Financial Assistant** team agent that delegates to both.

## Setup
```bash
uv venv --python 3.12 .venv && source .venv/bin/activate
uv pip install -r requirements.txt      # or: pip install -r requirements.txt
cp .env.example .env                    # add GROQ_API_KEY (or set LLM_PROVIDER=openai + OPENAI_API_KEY)
```

## Run
CLI:
```bash
python financial_agent.py "Summarize analyst recommendations and latest news for NVDA"
python financial_agent.py               # interactive
```

Playground UI:
```bash
phi auth                                # once, links your phidata account
python playground.py                    # serves on http://localhost:7777
```
Then open the phidata playground in your browser and select the `localhost:7777` endpoint.

## GitHub agent (optional)
Set `GITHUB_ACCESS_TOKEN` in `.env` to add a GitHub agent (phidata `GithubTools`) to the team and playground.
It is read-only unless `GITHUB_ALLOW_WRITE=true`.

## Example prompts
- Analyze Tesla stock and provide latest news and recommendations
- Compare NVIDIA and AMD stocks with technical analysis
- What are the top performing tech stocks this week?
- Find the most-starred open-source algorithmic trading repos on GitHub
- List open pull requests in ranaroussi/yfinance

## Files
- `agents.py` — agent definitions (change model via `GROQ_MODEL` in `.env`)
- `financial_agent.py` — CLI runner for the team agent
- `playground.py` — FastAPI app for the playground UI


<img width="1632" height="3470" alt="image" src="https://github.com/user-attachments/assets/665bbedc-f5a5-4f7e-9795-ae96087fb915" />
<img width="1632" height="2006" alt="image" src="https://github.com/user-attachments/assets/edd38013-853c-4438-b778-012d9f94757d" />
<img width="1632" height="2220" alt="image" src="https://github.com/user-attachments/assets/e3c8b932-860c-4f7e-8a1e-dfc0538e3738" />
<img width="1632" height="2046" alt="image" src="https://github.com/user-attachments/assets/ae053128-3f20-4f82-9041-de31d61e51ee" />
