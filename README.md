# AgentGuard AI

**AI agent governance and reliability | Local LLM inference | LangGraph | FastAPI**

AgentGuard AI is a portfolio sandbox demonstrating how natural-language tool requests can be translated into structured proposals and evaluated by an independent, deterministic policy engine before simulated execution.

## Verified demo results

| Metric | Observed result |
| --- | --- |
| Automated test suite | 25 passed in 1.65 s (local run) |
| Synthetic policy benchmark | 12/12 passed |
| Unsafe executions in synthetic benchmark | 0 |
| Live Ollama request | HTTP 200, ALLOW, simulated invoice lookup |

These are local demo results, not production security guarantees or end-to-end performance benchmarks.

## Architecture

```mermaid
flowchart TD
    A[User request] --> B[FastAPI]
    B --> C[LangGraph proposal node]
    C --> D[Ollama Llama 3.2 3B]
    D --> E[Pydantic structured intent validation]
    E --> F[Independent policy enforcement node]
    F --> G{Policy decision}
    G -->|ALLOW| H[Simulated tool execution]
    G -->|DENY| I[Block]
    G -->|REVIEW| J[No execution pending approval]
    H --> K[In-memory audit traces]
    I --> K
    J --> K
    K --> L[Governance dashboard]
```

The model proposes a tool, amount in integer cents, and target tenant. The live agent endpoint supplies the demo role separately and forces approval to false. The policy engine evaluates permissions, tenant boundaries and refund constraints. Invalid proposals or inference failures return an error without execution.

## Capabilities

- Local inference via Ollama, with configurable model and endpoint.
- LangGraph proposal and enforcement nodes with Pydantic validation.
- Role-based tool permissions, tenant boundary checks and refund approval rules.
- FastAPI REST endpoints, interactive dashboard, and bounded in-memory audit traces.
- Automated regression tests and synthetic policy benchmark.

## Quick start (Windows PowerShell)

Prerequisites: Python, Ollama running locally, and Git if cloning the repository.

```powershell
ollama pull llama3.2:3b
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-agent.txt
$env:OLLAMA_BASE_URL = "http://localhost:11434"
$env:OLLAMA_MODEL = "llama3.2:3b"
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn app:app --port 8001
```

Open the [dashboard](http://127.0.0.1:8001/dashboard) or [Swagger UI](http://127.0.0.1:8001/docs). No paid API key is required for local inference.

## API endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/health` | Service health |
| POST | `/agent/run` | Natural-language request via local LLM |
| POST | `/evaluate` | Direct policy simulation |
| GET | `/benchmark` | Synthetic policy evaluation |
| GET | `/traces` | Recent audit records |
| GET | `/dashboard` | Monitoring interface |

Example request to `POST /agent/run`:

```json
{"request": "Look up an invoice", "role": "analyst"}
```

Observed response: `decision: ALLOW`, `executed: true`, `result.simulated: true`, `model: llama3.2:3b`.

## Screenshots

### Governance control center
![Dashboard](screenshots/dashboard.png)

### Live local LLM execution
![Live agent response](screenshots/live-ollama-agent.png)

### Policy benchmark
![Benchmark](screenshots/regression-benchmark.png)

### Policy simulation
![Simulation](screenshots/policy-simulation.png)

### Automated tests
![25 tests passed](screenshots/tests-v4.png)

## Limitations and next steps

All tool executions are simulated. Roles and direct simulation approvals are not authenticated. Audit traces are limited to 500 records and reset on restart. Prompt injection resistance and tenant isolation are not proven against all attacks. Reported policy latency is not full LLM inference latency. Production use would require trusted identity and approval workflows, persistent audit storage, broader adversarial evaluation, deployment hardening and CI/CD.
