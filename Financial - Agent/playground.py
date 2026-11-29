"""Serve the agents: Phidata playground API (/v1) + a built-in chat UI at http://localhost:7777/."""
from pathlib import Path
from typing import Dict, Tuple

from fastapi import Form, HTTPException
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from starlette.concurrency import iterate_in_threadpool
from phi.agent import Agent
from phi.playground import Playground, serve_playground_app

from agents import all_agents, multi_agent

AGENTS = [multi_agent, *all_agents]

app = Playground(agents=AGENTS).get_app()

# One agent copy per (browser session, agent) so each chat keeps its own memory.
_sessions: Dict[Tuple[str, str], Agent] = {}


def _agent_for(session_id: str, name: str) -> Agent:
    key = (session_id, name)
    if key not in _sessions:
        base = next((a for a in AGENTS if a.name == name), None)
        if base is None:
            raise HTTPException(status_code=404, detail=f"Unknown agent: {name}")
        _sessions[key] = base.deep_copy()
    return _sessions[key]


@app.get("/", include_in_schema=False)
async def index():
    return FileResponse(Path(__file__).parent / "static" / "index.html")


@app.get("/api/agents")
async def list_agents():
    return JSONResponse([{"name": a.name, "role": a.role or "Team lead: delegates to the other agents"} for a in AGENTS])


@app.post("/api/chat")
async def chat(message: str = Form(...), agent: str = Form(...), session_id: str = Form(...)):
    runner = _agent_for(session_id, agent)

    async def stream():
        try:
            # Sync streaming in a threadpool: phidata's Gemini model has no async streaming.
            async for chunk in iterate_in_threadpool(runner.run(message, stream=True)):
                if chunk.content:
                    yield chunk.content
        except Exception as e:  # surface model/API errors (e.g. rate limits) in the UI
            yield f"\n\n**Error:** {type(e).__name__}: {str(e)[:500]}"

    return StreamingResponse(stream(), media_type="text/plain; charset=utf-8")


if __name__ == "__main__":
    serve_playground_app("playground:app", reload=True)
