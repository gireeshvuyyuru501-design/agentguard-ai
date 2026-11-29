from collections import deque
from threading import Lock
from pathlib import Path
from datetime import datetime, timezone
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel, StrictInt, StrictBool
from agentguard import Action, run, benchmark

app = FastAPI(title='AgentGuard AI — sandbox', version='0.4.0')
traces = deque(maxlen=500)
lock = Lock()
class Proposal(BaseModel):
    role: str
    tool: str
    amount: StrictInt = 0
    approved: StrictBool = False
    target_tenant: str = 'demo'
@app.get('/health')
def health(): return {'status':'ok','mode':'simulation'}
@app.post('/evaluate')
def evaluate_proposal(p: Proposal):
    result = run(Action(**p.model_dump()))
    with lock:
        traces.appendleft({'timestamp':datetime.now(timezone.utc).isoformat(), 'role':p.role,'tool':p.tool,**result})
    return result
@app.get('/benchmark')
def eval_suite(): return benchmark()
@app.get('/traces')
def audit_traces():
    with lock: return list(traces)
@app.get('/dashboard', include_in_schema=False)
def dashboard(): return FileResponse(Path(__file__).with_name('dashboard.html'))

from typing import Literal
from fastapi import HTTPException
from pydantic import Field
from agent_workflow import build_graph
import os

class AgentRequest(BaseModel):
    request: str = Field(min_length=1, max_length=2000)
    role: Literal['analyst','finance'] = 'analyst'

@app.post('/agent/run')
def agent_run(p: AgentRequest):
    try:
        state = build_graph().invoke(p.model_dump())
    except Exception:
        raise HTTPException(502, 'Ollama proposal failed; check local model, service and LangGraph installation. No action executed.') from None
    result = state['result']
    with lock:
        traces.appendleft({'timestamp':datetime.now(timezone.utc).isoformat(), 'role':p.role,'tool':state['intent']['tool'],**result})
    return {'mode':'ollama_sandbox','model':os.getenv('OLLAMA_MODEL','llama3.2:3b'),'proposal':state['intent'],'role':p.role,'approval':False,**result}
