# Financial Agent

A multi-agent stock research assistant built with Phidata. A **Financial Assistant** team-lead agent
splits your question into tasks for two specialists, then merges their answers into one cited report:

- **Finance AI Agent:** live prices, fundamentals, analyst ratings and technical indicators (yfinance)
- **Web Search Agent:** latest financial news with sources (DuckDuckGo)

Works with **Gemini, Groq or OpenAI**. One setting in `.env` switches every agent.

## Setup
```bash
git clone https://github.com/RAGHAV-111/Financial-Agent.git
cd "Financial-Agent/Financial - Agent"
uv venv --python 3.12 .venv && source .venv/bin/activate
uv pip install -r requirements.txt      # or: pip install -r requirements.txt
cp .env.example .env                    # then add your API key
```

Pick a provider in `.env`:

| Provider | Set | API key | Default model |
|---|---|---|---|
| Gemini | `LLM_PROVIDER=gemini` | `GOOGLE_API_KEY` | `gemini-flash-lite-latest` |
| Groq (default) | `LLM_PROVIDER=groq` | `GROQ_API_KEY` | `llama-3.3-70b-versatile` |
| OpenAI | `LLM_PROVIDER=openai` | `OPENAI_API_KEY` | `gpt-4o-mini` |

Override the model with `GEMINI_MODEL`, `GROQ_MODEL` or `OPENAI_MODEL`.

## Run

**Chat UI (recommended)**
```bash
python playground.py                    # open http://localhost:7777
```
Pick an agent from the dropdown and ask a question. Answers stream in as they're written, and each
browser session keeps its own conversation memory. Click **New chat** to start fresh.

**Command line**
```bash
python financial_agent.py "Summarize analyst recommendations and latest news for NVDA"
python financial_agent.py               # interactive
```

**Phidata playground (optional)**: the same server also exposes Phidata's `/v1` API. Run `phi auth` once,
then select the `localhost:7777` endpoint at phidata.app/playground.

## Rate limits
Gemini's free tier allows about 15 requests per minute, and one team question uses several model calls.
When Gemini returns a 429, the app waits and retries automatically (up to 6 times, set with
`GEMINI_MAX_RETRIES`), so replies may pause briefly instead of failing.

## GitHub agent (optional)
Set `GITHUB_ACCESS_TOKEN` in `.env` to add a GitHub agent (phidata `GithubTools`) to the team.
It is read-only unless `GITHUB_ALLOW_WRITE=true`.

## Example prompts
- Analyze Tesla stock and provide latest news and recommendations
- Compare NVIDIA and AMD stocks with technical analysis
- What are the top performing tech stocks this week?
- Find the most-starred open-source algorithmic trading repos on GitHub
- List open pull requests in ranaroussi/yfinance

## Files
- `agents.py`: agent definitions, LLM provider switch and Gemini rate-limit retry
- `playground.py`: FastAPI server for the chat UI (`/api/chat`, `/api/agents`) and the Phidata `/v1` API
- `static/index.html`: the chat UI
- `financial_agent.py`: command-line runner for the team agent



<img width="2704" height="1756" alt="image" src="https://github.com/user-attachments/assets/e3232bc5-1783-4746-b7a3-46170e36f2ed" />


<img width="2704" height="1756" alt="image" src="https://github.com/user-attachments/assets/6fa6cfaa-4914-4008-9250-5491ff2701e9" />

<img width="2704" height="1756" alt="image" src="https://github.com/user-attachments/assets/5c132bad-6c18-41f7-a5fc-7e79d0518d60" />



<img width="1632" height="3470" alt="How it's built" src="https://github.com/user-attachments/assets/665bbedc-f5a5-4f7e-9795-ae96087fb915" />
<img width="1632" height="2006" alt="How your question reaches the team" src="https://github.com/user-attachments/assets/edd38013-853c-4438-b778-012d9f94757d" />
<img width="1632" height="2220" alt="How the team finds the answer" src="https://github.com/user-attachments/assets/e3c8b932-860c-4f7e-8a1e-dfc0538e3738" />
<img width="1632" height="2046" alt="How the answer reaches your screen" src="https://github.com/user-attachments/assets/ae053128-3f20-4f82-9041-de31d61e51ee" />
