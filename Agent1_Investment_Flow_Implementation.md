# Agent 1 (Investment Flow, Products & Strategy) — Comprehensive Implementation Doc

**Stack:** Agno 2 (FastAPI) • AG-UI / CopilotKit • React/Next.js • EXA, FRED, Alpha Vantage, yfinance

## 0) Design goals

**Deterministic, low-hallucination pipeline:** strict structured outputs (Pydantic), tool-first grounding, and explicit orchestration.

**Transparent by default:** live streaming + per-tool events + per-field provenance (source, retrieved_at, method).

**Single public endpoint:** only the coordinator is exposed to CopilotKit; internal agents/tools remain private.

**Streaming UX:** SSE from FastAPI (agent.arun(..., stream=True)) into CopilotKit runtime.

## 1) Orchestration choice — Workflow-as-Coordinator over Team-only

**Why a Workflow coordinator?**

Your flow is well-defined (Econ → Flows → Synthesis → Risk), so a deterministic Workflow offers reproducible steps, typed hand-offs and fine control over when to stream partial state.

You still get multi-agent benefits by invoking specialized Agents inside the workflow (EconAgent, FlowsAgent). Teams are excellent when you want an AI coordinator to dynamically delegate; here we want minimal variance.

**Pattern:** a top-level InvestmentWorkflow (the only public endpoint) calls:

- EconAgent → normalized "econ_table"
- FlowsAgent → normalized "flow_table"
- Deterministic synthesis function (no LLM) → "synthesis_table" using weights & rules
- Optional RiskAgent → "risk_matrix"

Workflow steps can update UI state incrementally (JSON Patch deltas) for an engaging, inspectable run.

If later you want adaptive delegation (e.g., add a News/Sentiment agent), wrap your Econ/Flows agents in a Team (mode = coordinate) and invoke that team from the workflow as a single step.

## 2) Output schema (the contract)

**Pydantic models (Agno 2 structured output)**

Use `output_schema` for every agent that returns model-generated content; use plain Python for the deterministic synthesis step.

```python
# backend/schemas.py
from pydantic import BaseModel, Field
from typing import List, Optional, Literal
from datetime import datetime

class Provenance(BaseModel):
    source: str                      # e.g., "FRED: GDPC1"
    retrieved_at: datetime           # ISO timestamp
    method: str                      # "FRED_API" | "ALPHA_VANTAGE" | "YFINANCE" | "EXA"
    url: Optional[str] = None        # if applicable

class EconRow(BaseModel):
    region: str
    asset_type: Literal["Equity","Bonds","Real Estate","Alternatives"]
    growth: float
    policy: float
    valuation: float
    score: float
    meta: Provenance

class FlowRow(BaseModel):
    region: str
    product_type: Literal["Equities","Bonds","Property","Alternatives"]
    net_flows_6m: float
    momentum: Literal[-1,0,1]
    strategy_tags: List[str]
    score: float
    meta: Provenance

class SynthesisRow(BaseModel):
    region: str
    bucket: Literal["Equity","Bonds","Property","Alternatives"]
    econ_score: Optional[float]
    flow_score: Optional[float]
    final_score: float
    approach: Literal["growth","income","passive","hedged","quality","duration"]
    why: List[str]
    meta: List[Provenance]           # combine contributing sources

class RiskCell(BaseModel):
    factor: Literal["Currency","Politics","Liquidity","Correlation"]
    region: str
    value: float
    meta: Provenance

class Agent1Output(BaseModel):
    econ_table: List[EconRow]
    flow_table: List[FlowRow]
    synthesis_table: List[SynthesisRow]
    risk_matrix: List[RiskCell]
    weights: dict                    # {"econ":0.3,"flows":0.7}
    toggles: dict                    # {"econOnly":False,"flowsOnly":False}
    scenario: str                    # "None"|"Recession"|...
    run_id: str
    as_of: datetime
```

Enforcing structure with `output_schema` (and optionally `structured_outputs=True`) is a first-class pattern in Agno v2.

## 3) Backend (FastAPI + Agno 2)

### 3.1 Agents & Tools

Create thin, single-responsibility agents with only the tools they need:

- **EconAgent** — FRED (macro), EXA (docs if needed), optional Alpha Vantage (rates/FX)
- **FlowsAgent** — Alpha Vantage (fund/ETF proxies), yfinance (fund/ETF prices, volumes), EXA for filings/news if required
- **RiskAgent** (optional) — computes factor sensitivities or annotates risks from sources

Each tool returns normalized rows with Provenance populated (source string, timestamp, method, url).
If an LLM synthesizes anything, it must return `output_schema=...` to reduce drift.

Tool transparency events: model your tool wrappers to emit AG-UI tool events (start/result/end) so the right-rail can visualize them.

```python
# backend/tools/fred_tool.py
from ag_ui.core import EventType, ToolCallStartEvent, ToolCallResultEvent, ToolCallEndEvent
import httpx, uuid, datetime

class FredTool:
    def __init__(self, api_key: str, base_url="https://api.stlouisfed.org/fred"):
        self.api_key = api_key
        self.base_url = base_url

    async def series(self, series_id: str, event_sink):
        call_id = str(uuid.uuid4())
        await event_sink(ToolCallStartEvent(type=EventType.TOOL_CALL_START,
                                           toolCallId=call_id, toolCallName=f"FRED:{series_id}"))
        # ... fetch & normalize ...
        async with httpx.AsyncClient() as client:
            r = await client.get(f"{self.base_url}/series/observations", params={
                "series_id": series_id, "api_key": self.api_key, "file_type": "json"
            })
            data = r.json()
        await event_sink(ToolCallResultEvent(type=EventType.TOOL_CALL_RESULT,
                                             toolCallId=call_id, content="ok"))
        await event_sink(ToolCallEndEvent(type=EventType.TOOL_CALL_END, toolCallId=call_id))
        return data  # your normalization returns rows + Provenance
```

AG-UI tool-event pattern is documented for visualization and trust.

Repeat similar wrappers for EXA, Alpha Vantage, yfinance (or Agno's built-in YFinance tools where suitable).

### 3.2 Specialized Agents

```python
# backend/agents/econ_agent.py
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from schemas import EconRow, Agent1Output   # reference classes
from tools.fred_tool import FredTool

econ_agent = Agent(
    name="econ_agent",
    model=OpenAIChat(id="gpt-4o"),
    output_schema=list[EconRow],                  # strict table out
    structured_outputs=True,                      # model-enforced when supported
    instructions=[
        "Return only EconRow objects list.",
        "Do not estimate values; use provided tool results.",
        "Attach provenance for every row."
    ],
    add_datetime_to_context=True,                 # correct parameter name
    stream_intermediate_steps=True                # for tool transparency
)
```

The structured-output pattern with Pydantic models is idiomatic Agno.

### 3.3 Workflow coordinator (only public endpoint)

```python
# backend/workflows/investment_workflow.py
from agno.workflow import Workflow
from agno.types import RunOutputEvent
from typing import AsyncIterator
from schemas import Agent1Output, EconRow, FlowRow, SynthesisRow, RiskCell, Provenance
from agents.econ_agent import econ_agent
from agents.flows_agent import flows_agent
from ag_ui.core import EventType, StateDeltaEvent

class InvestmentWorkflow(Workflow):
    name: str = "agent1_investment_workflow"

    async def arun(self, payload: dict, stream: bool = False) -> AsyncIterator:
        # 1) Econ
        if stream:
            yield RunOutputEvent(event="RunContent", content="🔎 Fetching economic indicators…")

        # Stream agent execution with tool events
        async for event in econ_agent.arun(payload["econ_query"], stream=stream):
            if stream:
                yield event  # Forward Agno events (ToolCallStarted, etc.)

        econ_rows = event.result if hasattr(event, 'result') else []

        # stream delta to UI (JSON Patch style)
        if stream:
            yield StateDeltaEvent(event="StateDelta", delta=[{
                "op":"add", "path":"/econ_table", "value":[e.dict() for e in econ_rows]
            }])

        # 2) Flows
        if stream:
            yield RunOutputEvent(event="RunContent", content="📈 Gathering fund flows…")

        async for event in flows_agent.arun(payload["flow_query"], stream=stream):
            if stream:
                yield event

        flow_rows = event.result if hasattr(event, 'result') else []

        if stream:
            yield StateDeltaEvent(event="StateDelta", delta=[{
                "op":"add", "path":"/flow_table", "value":[f.dict() for f in flow_rows]
            }])

        # 3) Deterministic synthesis (no LLM)
        if stream:
            yield RunOutputEvent(event="RunContent", content="⚖️ Computing synthesis…")

        syn: list[SynthesisRow] = synthesize(econ_rows, flow_rows, payload["weights"], payload["toggles"], payload["scenario"])

        if stream:
            yield StateDeltaEvent(event="StateDelta", delta=[{
                "op":"add", "path":"/synthesis_table", "value":[s.dict() for s in syn]
            }])

        # 4) Risk (optional)
        # risk = risk_agent.run(...)
        risk: list[RiskCell] = []

        # Final object (also returned as the workflow result)
        output = Agent1Output(
            econ_table=econ_rows, flow_table=flow_rows,
            synthesis_table=syn, risk_matrix=risk,
            weights=payload["weights"], toggles=payload["toggles"],
            scenario=payload["scenario"], run_id=payload["run_id"], as_of=payload["as_of"]
        )

        if stream:
            yield RunOutputEvent(event="RunContent", content="✅ Complete")
            yield RunOutputEvent(event="RunCompleted", result=output)

        return output
```

**Why Workflow here:** clearly defined multi-step process, typed deltas to UI, and less coordinator "creativity" than an AI Team.

### 3.4 FastAPI + AG-UI compatible streaming endpoint

Use CopilotKit's AG-UI events and `agent.arun(..., stream=True)` in handlers.

```python
# backend/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from ag_ui.core import RunAgentInput, EventEncoder, RunStartedEvent, RunFinishedEvent, \
    TextMessageStartEvent, TextMessageContentEvent, TextMessageEndEvent, EventType
from workflows.investment_workflow import InvestmentWorkflow
import asyncio, json, uuid, datetime

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"], allow_methods=["*"], allow_headers=["*"])

workflow = InvestmentWorkflow()

@app.post("/agent")
async def run_coordinator(input_data: RunAgentInput):
    async def generate_events():
        encoder = EventEncoder()

        # RUN_STARTED
        yield encoder.encode(RunStartedEvent(type="RUN_STARTED",
                                             threadId=input_data.thread_id or "default",
                                             runId=input_data.run_id))

        # TEXT_MESSAGE_START
        message_id = f"msg_{input_data.run_id}"
        yield encoder.encode(TextMessageStartEvent(type="TEXT_MESSAGE_START",
                                                  messageId=message_id, role="assistant"))

        # 1) Execute workflow with STREAMING
        payload = json.loads(input_data.messages[-1].content or "{}")

        # Use Agno's native streaming and map events to AG-UI
        async for ev in workflow.arun(payload, stream=True):
            if ev.event == "RunStarted":
                # Already handled above
                continue
            elif ev.event == "RunContent":
                yield encoder.encode(TextMessageContentEvent(type="TEXT_MESSAGE_CONTENT",
                                                             messageId=message_id, delta=ev.content))
            elif ev.event == "ToolCallStarted":
                yield encoder.encode(ToolCallStartEvent(type="TOOL_CALL_START",
                                                        toolCallId=ev.tool_call_id, toolCallName=ev.tool_name))
            elif ev.event == "ToolCallCompleted":
                yield encoder.encode(ToolCallResultEvent(type="TOOL_CALL_RESULT",
                                                         toolCallId=ev.tool_call_id, content=ev.result))
                yield encoder.encode(ToolCallEndEvent(type="TOOL_CALL_END", toolCallId=ev.tool_call_id))
            elif ev.event == "StateDelta":
                # Custom event for UI state updates
                yield encoder.encode(ev)  # Pass through AG-UI StateDeltaEvent
            elif ev.event == "RunCompleted":
                # Handle at end
                continue

        # TEXT_MESSAGE_END
        yield encoder.encode(TextMessageEndEvent(type="TEXT_MESSAGE_END", messageId=message_id))

        # RUN_FINISHED
        yield encoder.encode(RunFinishedEvent(type="RUN_FINISHED",
                                              threadId=input_data.thread_id or "default",
                                              runId=input_data.run_id))

    return StreamingResponse(generate_events(), media_type="text/event-stream")
```

**Streaming setting:** Agno v2 uses `Agent.arun(..., stream=True)` which returns `AsyncIterator[RunOutputEvent]`. Map these events to AG-UI events in your FastAPI SSE bridge.

## 4) Frontend (Next.js + CopilotKit runtime)

### 4.1 Wire the runtime to your FastAPI endpoint

```typescript
// app/api/copilotkit/route.ts
import { CopilotRuntime, copilotRuntimeNextJSAppRouterEndpoint } from "@copilotkit/runtime";
import { HttpAgent } from "@ag-ui/client";
import { NextRequest } from "next/server";

const agnoAgent = new HttpAgent({
  url: process.env.AGNO_URL || "http://localhost:8000/agent",
  headers: { "Content-Type": "application/json" }
});

const runtime = new CopilotRuntime({ agents: { mainAgent: agnoAgent } });

export const POST = async (req: NextRequest) => {
  const { handleRequest } = copilotRuntimeNextJSAppRouterEndpoint({ runtime, endpoint: "/api/copilotkit" });
  return handleRequest(req);
};
```

This is the documented "complete setup" to bridge CopilotKit ⇄ FastAPI agent.

### 4.2 UI state & run wiring (AG-UI hooks)

`useCoAgent` for agent-scoped state sync (weights, region, scenario, lastRunAt).

`useCoAgentStateRender` to render node/status (thinking/executing/success) and show state deltas/logs.

```typescript
// components/Agent1Page.tsx
'use client';
import { CopilotKit } from "@copilotkit/react-core";
import { useCoAgent, useCoAgentStateRender } from "@copilotkit/react-core";

type Agent1State = {
  weights: { econ: number; flows: number };
  toggles: { econOnly: boolean; flowsOnly: boolean };
  scenario: "None" | "Recession" | "PolicyChange" | "GeoShock";
  econ_table?: any[]; flow_table?: any[]; synthesis_table?: any[]; risk_matrix?: any[];
  tool_logs?: any[]; error?: string; result?: any;
};

export default function Agent1Page() {
  const { state, setState, run, running } = useCoAgent<Agent1State>({
    name: "agent1_investment_workflow",
    initialState: { weights: { econ: 0.3, flows: 0.7 }, toggles: { econOnly:false, flowsOnly:false }, scenario: "None" }
  });

  // render status from stream
  useCoAgentStateRender({
    name: "agent1_investment_workflow",
    render: ({ state, status }) => {
      // status = 'thinking' | 'executing' | 'success' | 'error'
      return null;
    }
  });

  const trigger = async () => {
    await run(JSON.stringify({
      econ_query: {/* params */},
      flow_query: {/* params */},
      weights: state.weights, toggles: state.toggles, scenario: state.scenario,
      run_id: crypto.randomUUID(), as_of: new Date().toISOString()
    }));
  };

  return (
    <CopilotKit runtimeUrl="/api/copilotkit" agent="mainAgent">
      {/* left sidebar config ... */}
      <button onClick={trigger} disabled={running}>Run</button>

      {/* tabs */}
      <EconTable rows={state.econ_table || []} />
      <FlowTable rows={state.flow_table || []} />
      <Synthesis rows={state.synthesis_table || []} />
      <RiskMatrix rows={state.risk_matrix || []} />
      <ToolTransparencyViewer />
    </CopilotKit>
  );
}
```

**Why this works well:**

The workflow emits STATE_DELTA events (JSON Patch). `useCoAgent` merges them into state, so tables update in-place as steps complete.

The backend can also emit `TOOL_CALL_*` events which your `ToolTransparencyViewer` renders (progress, inputs, results).

### 4.3 Tool transparency viewer (UI)

A ready pattern shows how to subscribe to AG-UI events and display per-tool progress and results.

## 5) Data & tools integration

**Preferred sources & wrappers**

- **EXA Search** — discovery/citations; normalize to {title, url, snippet, retrieved_at} and pass URL into Provenance.url.
- **FRED API** — macro series; normalize to {region, indicator, value, as_of} rows; Provenance.source = f"FRED:{series_id}".
- **Alpha Vantage** — FX/rates/ETF time-series; compute net flow proxies where possible (or use holdings/volume as signals).
- **yfinance** — fund/ETF prices/volumes; enrich strategy tags or momentum; Agno includes YFinance tools patterns.

Emit `TOOL_CALL_START` / `RESULT` / `END` around each API call to populate the transparency rail.

## 6) Decision synthesis (deterministic)

Implement the 30/70 weighted synthesis in pure Python with scenario adjustments. This avoids LLM drift in numeric combination and preserves repeatability across runs. (Use the same logic you mocked in your UI prototype.)

## 7) Streaming & compliance

**Do we need to set streaming=True?** Yes—at call time. Use `await agent.arun(user_message, stream=True)` which yields `RunOutputEvent` objects; map these to AG-UI events in your FastAPI SSE bridge.

**Tool transparency in Agno 2:** Use Agno's native tool events (`ToolCallStarted`, `ToolCallCompleted`) with `stream_intermediate_steps=True` and map them to AG-UI events in your FastAPI SSE bridge.

**Structured output enforcement:** use `output_schema` (Pydantic) for LLM-produced tables with `structured_outputs=True`, or set `response_format={"type":"json_object"}` when you need raw JSON mode.

## 8) State management

**Per-run state:** keep it ephemeral inside the workflow, and stream STATE_DELTA patches so the UI mirrors progress (econ → flows → synthesis).

**Cross-run memory:** optional. If you later need "remember last weights/region" or audit trails, attach storage/memory to the coordinator (Agno provides storage hooks) and persist snapshots on the server.

This app can start stateless; your UI already persists knobs (weights/region/scenario) in React state and sends them in the payload each run.

## 9) Security, configs, deployment

- Use env vars for keys & backend URL (FRED_API_KEY, ALPHA_VANTAGE_API_KEY, EXA_API_KEY, AGNO_URL).
- Configure CORS for your Next.js origin.
- Add auth headers at HttpAgent if needed (JWT, key).

## 10) Test plan (critical)

- **Schema validation:** unit-test that econ_agent.run() returns List[EconRow] with non-empty meta.
- **Stream integrity:** mock FRED/Alpha Vantage and assert the frontend receives ordered RUN_*, TEXT_MESSAGE_*, STATE_DELTA, TOOL_CALL_* events.
- **Deterministic synthesis:** identical input ⇒ identical synthesis_table.
- **Provenance completeness:** every row across all tables has Provenance attached.
- **Error paths:** simulate timeouts → emit tool error events and degrade gracefully in UI.

## 11) Folder structure

```
/backend
  /agents
    econ_agent.py
    flows_agent.py
    risk_agent.py
  /tools
    fred_tool.py
    alpha_vantage_tool.py
    exa_tool.py
    yfinance_tool.py
  /workflows
    investment_workflow.py
  schemas.py
  main.py

/frontend
  /app
    /api/copilotkit/route.ts
    /agent1/page.tsx
  /components
    EconTable.tsx
    FlowTable.tsx
    Synthesis.tsx
    RiskMatrix.tsx
    ToolTransparencyViewer.tsx
```

## 12) Quick answers to your specific asks

**"Do we need to set streaming=True?"** Yes—use `stream=True` on agent calls (or stream workflow yields) to deliver SSE deltas to the UI.

**"How to make sure structured output?"** Use `output_schema=...` (Pydantic) with `structured_outputs=True` for agent outputs and/or JSON mode with explicit field rules.

**"Multi-agent pattern?"** Yes—keep agents specialized; coordinate with a Workflow (deterministic) and expose only the coordinator endpoint to CopilotKit.

**"Frontend-backend integration?"** FastAPI endpoint emits AG-UI events; Next.js route.ts registers an HttpAgent to that endpoint; React uses useCoAgent + useCoAgentStateRender to bind streaming deltas into your tabs.

## UI ↔ Backend Contract Alignment

### Left sidebar (Thesis Setup)
- Region / Currency / Horizon / Lookbacks → sent in the workflow payload (econ_query, flow_query, etc.).
- Weights + toggles (Economic-only / Flows-only) → weights, toggles in payload; used by deterministic synthesis.
- Scenario preset → scenario in payload; affects synthesis and risk.
- Preview / Run / Publish → Preview = dry-run tool pings; Run = coordinator workflow; Publish = snapshot API.

### Main tabs
- **Economic Outlook table** → STATE_DELTA adds econ_table (array of EconRow). UI shows numeric columns + per-cell provenance tooltip from row.meta (source, as-of, url).
- **Fund Flows table** → STATE_DELTA adds flow_table (FlowRow). UI renders net-flows, momentum arrow, strategy tags, score + provenance tooltip.
- **Synthesis** → STATE_DELTA adds synthesis_table (SynthesisRow). UI stacked bar reflects 30/70 (or toggles), final_score, approach, "why" chips, plus merged provenance badges.
- **Risk & Scenarios** → STATE_DELTA adds risk_matrix (RiskCell). UI heatmap labels use value; tooltips show meta.

### Right rail
- **Run Log** → stream AG-UI events from the workflow and tools:
  - TEXT_MESSAGE_* for narrative status ("Fetching…", "Scoring…").
  - TOOL_CALL_START / RESULT / END from EXA/FRED/AlphaVantage/yfinance wrappers.
  - Errors emitted as TOOL_CALL_ERROR (render as red chips).
- **Snapshots** → dedicated endpoint returns list + lets UI "Publish" current Agent1Output.

### Header / Mode
- Executive/Analyst switch → UI local state only; both consume same state but Analyst reveals Econ/Flows tabs by default.
- As-of badges → as_of field on Agent1Output + each row's meta.retrieved_at.

## UX guarantees preserved

- **Structured transparency:** every data row has meta = {source, retrieved_at, method, url}; UI surfaces this in tooltips/badges.
- **Deterministic math:** 30/70 weighting and scenario adjustments are pure Python in the workflow (not LLM).
- **Streaming UX:** coordinator yields STATE_DELTA in step order → tables populate progressively; log shows tool calls in real time.
- **Single endpoint:** CopilotKit HttpAgent points only to /agent (the coordinator/workflow).

## Minor gaps to close (quick fixes)

### Snapshot API
Add POST /snapshots (body: Agent1Output) and GET /snapshots (list).
UI's "Publish snapshot" button hits POST; right-rail reads via GET on load.

### Empty/Error states
Send STATE_DELTA with error on tool/API failure; tables render "No data" + retry affordance.
Skeleton rows while waiting for deltas.

### Schema keys ↔ columns
Lock column IDs in UI to schema field names (growth, policy, valuation, score, etc.) to avoid drift.

### Provenance UX
Standardize the tooltip component to read meta consistently across all tables.
If meta.url exists, render as an external-link icon.

### Preview action
Implement a lightweight /agent/preview that pings tools (head requests or minimal queries) and returns a coverage report; right-rail logs results.

### Exec/Analyst mode persistence
Keep in client state; optional: store in snapshot metadata for audit of presentation context.

## Agno v2 Corrections Applied

### Key Updates from docs.agno.com validation:

1. **`response_model` → `output_schema`**: Agno v2 uses `output_schema` with optional `structured_outputs=True`
2. **`add_datetime_to_instructions` → `add_datetime_to_context`**: Correct parameter name
3. **Streaming semantics**: `Agent.arun(..., stream=True)` yields `AsyncIterator[RunOutputEvent]`
4. **Event mapping**: Map Agno events (`RunStarted`, `ToolCallStarted`, etc.) to AG-UI events in FastAPI
5. **Tool transparency**: Use `stream_intermediate_steps=True` instead of `show_tool_calls`
6. **Workflow streaming**: Use `async def arun()` with proper event forwarding

### Minimal code patches applied:

```python
# Agent definition (Agno v2-correct):
econ_agent = Agent(
    name="econ_agent",
    model=OpenAIChat(id="gpt-4o"),
    output_schema=list[EconRow],
    structured_outputs=True,          # model-enforced when supported
    instructions=[...],
    add_datetime_to_context=True,     # correct parameter
    stream_intermediate_steps=True    # for tool transparency
)
```

```python
# FastAPI SSE bridge (map Agno events → AG-UI):
async for ev in workflow.arun(payload, stream=True):
    if ev.event == "RunStarted":
        yield encoder.encode(RunStartedEvent(type="RUN_STARTED", ...))
    elif ev.event == "RunContent":
        yield encoder.encode(TextMessageContentEvent(type="TEXT_MESSAGE_CONTENT", ...))
    elif ev.event == "ToolCallStarted":
        yield encoder.encode(ToolCallStartEvent(type="TOOL_CALL_START", ...))
    elif ev.event == "ToolCallCompleted":
        yield encoder.encode(ToolCallResultEvent(type="TOOL_CALL_RESULT", ...))
        yield encoder.encode(ToolCallEndEvent(type="TOOL_CALL_END", ...))
```

## Appendix: When to consider an AI-coordinator Team

If your Step 1/2 need dynamic branching (e.g., "if flows are inconclusive, ask a news agent to verify"), wrap the two specialized agents in an Agno Team (mode = coordinate/collaborate/route) and call that Team inside the Workflow step. This preserves determinism at the outer level while unlocking AI-driven intra-step delegation.

---

You've now got everything to implement Agent 1 end-to-end with structured, transparent, streaming outputs and a clean React UX, fully aligned with Agno v2 APIs.