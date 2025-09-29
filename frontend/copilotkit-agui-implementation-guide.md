# AG-UI + CopilotKit UI Integration — Step-by-Step Implementation Guide

This is a complete, copy-and-adapt guide to add a real-time UI (Next.js) to your Python (FastAPI) agents using **AG-UI’s native SSE stream** and **CopilotKit shared state**. It covers the streaming protocol, schemas, backend endpoint, frontend wiring, and a live **Run Console** that shows stage progress, tool calls, and reasoning — with no custom websockets or polling.

---

## 0) What you’ll build

* **Transport:** AG-UI event stream over **SSE (Server-Sent Events)**.
* **Protocol:** One `STATE_SNAPSHOT` at start, then `STATE_DELTA` **JSON-Patch** updates until finish. Optional lifecycle, text, and tool-call events.
  docs.ag-ui.com (+1)
* **State sync:** CopilotKit’s `useCoAgent` hook for **bidirectional shared state** between your agent and UI.
  docs.copilotkit.ai (+1)
* **Frontend:** React/Next.js cards/tabs (your example) bound directly to the agent state **plus a Run Console** that streams logs and tool calls.
* **Backend:** FastAPI endpoint that emits AG-UI events and patches as your Econ/Flows/Synthesis agents run.

> **Why this approach:** it’s the **native** path for agent UIs — no ad-hoc event shapes, no manual diffing, no custom sockets — just AG-UI events + JSON Patch, parsed automatically by CopilotKit.
> copilotkit.ai (+1)

---

## 1) Shared state model (single source of truth)

Add these types to your backend (Pydantic or TypedDict). This is the shape the UI reads and you patch during the run.

```python
# models.py
from typing import List, Literal, Optional, TypedDict

Stage = Literal["econ", "flows", "synthesis"]
Status = Literal["idle", "running", "done", "error"]

class Provenance(TypedDict, total=False):
    source: str
    retrieved_at: str
    method: str
    url: Optional[str]

class SimpleEconRow(TypedDict):
    region: str
    asset_type: str
    growth: float
    policy: float
    valuation: float
    score: float
    meta: Provenance

class SimpleFlowRow(TypedDict):
    region: str
    product_type: str
    net_flows_6m: float
    momentum: int         # -1 | 0 | 1
    strategy_tags: List[str]
    score: float
    meta: Provenance

class SimpleSynthesisRow(TypedDict):
    region: str
    bucket: str
    econ_score: float
    flow_score: float
    final_score: float
    approach: str
    why: List[str]
    meta: List[Provenance]

class StageInfo(TypedDict, total=False):
    status: Status
    started_at: Optional[str]
    finished_at: Optional[str]

class ToolCall(TypedDict, total=False):
    stage: Stage
    name: str
    args: List[object]
    ts: str

class ConsoleLine(TypedDict, total=False):
    ts: str
    stage: Stage
    level: Literal["info", "debug", "warn", "error"]
    text: str

class SharedState(TypedDict, total=False):
    stages: dict[str, StageInfo]
    console: List[ConsoleLine]
    current_tools: List[ToolCall]
    econ: Optional[SimpleEconRow]
    flows: List[SimpleFlowRow]
    synthesis: Optional[SimpleSynthesisRow]
    weights: dict[str, float]
    toggles: dict[str, bool]
    run_id: str
    as_of: str
    exec_seconds: Optional[float]
```

**Initialize** a minimal snapshot at run start; everything else arrives as deltas. (AG-UI recommends initial `STATE_SNAPSHOT`, then `STATE_DELTA` patches for bandwidth-efficient updates.)
**Ref:** docs.ag-ui.com (+1)

---

## 2) Backend — FastAPI SSE endpoint (AG-UI events)

### 2.1 Install deps

```bash
poetry add fastapi uvicorn
# Starlette (SSE helpers) is already a FastAPI dependency
```

### 2.2 AG-UI event primitives

You can emit plain dicts with `type` and payload (AG-UI is just a JSON event stream over SSE). Event types we’ll use:

* `RUN_STARTED` / `RUN_FINISHED` (optional lifecycle)
* `STATE_SNAPSHOT` (full object once)
* `STATE_DELTA` (array of RFC 6902 patch ops)
  **Ref:** docs.ag-ui.com (+1)

```python
# events.py
import json
from typing import Any, Dict, List

def sse(event: Dict[str, Any]) -> bytes:
    """
    Encode as SSE: 'data: <json>\\n\\n'
    """
    return f"data: {json.dumps(event, ensure_ascii=False)}\n\n".encode("utf-8")

def snapshot_event(snapshot: Dict[str, Any]) -> Dict[str, Any]:
    return {"type": "STATE_SNAPSHOT", "snapshot": snapshot}

def delta_event(patch_ops: List[Dict[str, Any]]) -> Dict[str, Any]:
    return {"type": "STATE_DELTA", "delta": patch_ops}

def lifecycle_event(ev_type: str, payload: Dict[str, Any] | None = None) -> Dict[str, Any]:
    return {"type": ev_type, "payload": payload or {}}
```

### 2.3 Helpers to log, start/end stages, and tool calls

```python
# telemetry.py
from datetime import datetime, timezone
from events import delta_event

def iso_now() -> str:
    return datetime.now(timezone.utc).isoformat()

def stage_start(emit, stage: str):
    emit(delta_event([
        {"op":"replace","path":f"/stages/{stage}/status","value":"running"},
        {"op":"replace","path":f"/stages/{stage}/started_at","value":iso_now()},
        {"op":"add","path":"/console/-","value":{
            "ts": iso_now(), "stage": stage, "level":"info",
            "text": f"{stage.title()} Analysis Running"
        }},
    ]))

def stage_done(emit, stage: str):
    emit(delta_event([
        {"op":"replace","path":f"/stages/{stage}/status","value":"done"},
        {"op":"replace","path":f"/stages/{stage}/finished_at","value":iso_now()},
    ]))

def log_line(emit, stage: str, text: str, level="info"):
    emit(delta_event([
        {"op":"add","path":"/console/-","value":{
            "ts": iso_now(), "stage": stage, "level": level, "text": text
        }}
    ]))

def tool_call_start(emit, stage: str, name: str, args: list):
    emit(delta_event([
        {"op":"add","path":"/current_tools/-","value":{
            "stage":stage,"name":name,"args":args,"ts":iso_now()
        }},
        {"op":"add","path":"/console/-","value":{
            "ts": iso_now(), "stage": stage, "level":"debug",
            "text": f"• Calling {name} {args}"
        }},
    ]))

def tool_call_end(emit, stage: str, name: str, ok=True):
    emit(delta_event([
        {"op":"add","path":"/console/-","value":{
            "ts": iso_now(), "stage": stage,
            "level":"info" if ok else "warn",
            "text": f"• {name} {'completed' if ok else 'failed'}"
        }},
        # Optionally clear or filter current_tools; simplest is to reset:
        {"op":"replace","path":"/current_tools","value":[]},
    ]))
```

**Note:** The `STATE_DELTA` patches follow RFC 6902 (`op`, `path`, `value`) — the standard way AG-UI updates shared state efficiently.
**Ref:** docs.ag-ui.com (+1)

### 2.4 The streaming endpoint

```python
# app.py
import asyncio, time
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
from models import SharedState
from events import sse, snapshot_event, delta_event, lifecycle_event
from telemetry import iso_now, stage_start, stage_done, log_line, tool_call_start, tool_call_end

app = FastAPI()

@app.post("/analysis-run")
async def analysis_run(req: Request):
    body = await req.json() if req.headers.get("content-type","").startswith("application/json") else {}
    run_id = body.get("run_id") or f"run-{int(time.time())}"

    # initial snapshot
    state: SharedState = {
        "stages": {
            "econ": {"status":"idle","started_at":None,"finished_at":None},
            "flows": {"status":"idle","started_at":None,"finished_at":None},
            "synthesis": {"status":"idle","started_at":None,"finished_at":None},
        },
        "console": [],
        "current_tools": [],
        "econ": None,
        "flows": [],
        "synthesis": None,
        "weights": {"econ":0.5,"flows":0.5},
        "toggles": {"econOnly": False, "flowsOnly": False},
        "run_id": run_id,
        "as_of": iso_now(),
        "exec_seconds": None,
    }

    queue: asyncio.Queue = asyncio.Queue()
    started_at = time.perf_counter()

    def emit(evt: dict):
        queue.put_nowait(evt)

    async def econ_task():
        stage_start(emit, "econ")
        log_line(emit, "econ", "• The user wants to understand the general economic state of US")

        tool_call_start(emit, "econ", "get_some_some", ["US","-6m"])
        await asyncio.sleep(0.3)  # call external APIs here
        tool_call_end(emit, "econ", "get_some_some", ok=True)

        log_line(emit, "econ", "• The Fed interest has reduced, let me further check")
        tool_call_start(emit, "econ", "fetch_fomc_decision", ["2025-09-17"])
        await asyncio.sleep(0.3)
        tool_call_end(emit, "econ", "fetch_fomc_decision", ok=True)

        econ_result = {
            "region":"US","asset_type":"Equity",
            "growth":60.0,"policy":70.0,"valuation":35.0,"score":56.0,
            "meta":{"source":"FRED + sources","retrieved_at":iso_now(),"method":"COMPUTED"}
        }
        emit(delta_event([{"op":"replace","path":"/econ","value":econ_result}]))
        log_line(emit, "econ", "• Here is the detailed result of my Analysis")
        stage_done(emit, "econ")

    async def flows_task():
        stage_start(emit, "flows")
        tool_call_start(emit, "flows", "fetch_flows_proxy", ["SPY","QQQ","-6m"])
        await asyncio.sleep(0.4)
        tool_call_end(emit, "flows", "fetch_flows_proxy", ok=True)

        flows_result = [
            {"region":"US","product_type":"Equities","net_flows_6m":125.0,"momentum":1,
             "strategy_tags":["growth","momentum","large-cap","tech","quality"],"score":88.0,
             "meta":{"source":"Proxy SPY/QQQ", "retrieved_at":iso_now(), "method":"COMPUTED"}}
        ]
        emit(delta_event([{"op":"replace","path":"/flows","value":flows_result}]))
        stage_done(emit, "flows")

    async def synthesis_task():
        stage_start(emit, "synthesis")
        await asyncio.sleep(0.2)
        synth = {
            "region":"US","bucket":"Equity",
            "econ_score":56.0,"flow_score":88.0,"final_score":72.0,
            "approach":"quality","why":[],"meta":[]
        }
        emit(delta_event([{"op":"replace","path":"/synthesis","value":synth}]))
        # stream bullets
        for w in [
            "Macro resilient but moderating growth …",
            "Policy cut supportive but core inflation sticky …",
            "Flows strong tailwind; valuations rich → quality tilt …",
        ]:
            await asyncio.sleep(0.2)
            emit(delta_event([{"op":"add","path":"/synthesis/why/-","value":w}]))

        stage_done(emit, "synthesis")

    async def event_gen():
        # lifecycle + snapshot
        yield sse(lifecycle_event("RUN_STARTED", {"run_id": run_id}))
        yield sse(snapshot_event(state))

        # run all three
        tasks = [asyncio.create_task(econ_task()),
                 asyncio.create_task(flows_task()),
                 asyncio.create_task(synthesis_task())]

        # stream queue as events arrive
        while any(not t.done() for t in tasks) or not queue.empty():
            try:
                evt = await asyncio.wait_for(queue.get(), timeout=0.2)
                yield sse(evt)
            except asyncio.TimeoutError:
                continue

        exec_seconds = round(time.perf_counter() - started_at, 3)
        yield sse(delta_event([{"op":"replace","path":"/exec_seconds","value":exec_seconds}]))
        yield sse(lifecycle_event("RUN_FINISHED", {"run_id": run_id, "exec_seconds": exec_seconds}))

    return StreamingResponse(event_gen(), media_type="text/event-stream")
```

**Why SSE + JSON-Patch?** AG-UI standardizes event types and state deltas so frontends can apply patches in order and always reflect the latest agent state — no custom protocol needed.
**Ref:** docs.ag-ui.com (+1)

---

## 3) Frontend — Next.js + CopilotKit wiring

CopilotKit exposes a **runtime endpoint** and **React hooks** so your components bind to the agent’s shared state instantly.
**Ref:** docs.copilotkit.ai (+1)

### 3.1 Install

```bash
pnpm add @copilotkit/react-core @copilotkit/runtime @ag-ui/client
```

### 3.2 API route for the Copilot runtime (App Router)

```ts
// app/api/copilotkit/route.ts
import { NextRequest } from "next/server";
import {
  CopilotRuntime,
  ExperimentalEmptyAdapter,
  copilotRuntimeNextJSAppRouterEndpoint
} from "@copilotkit/runtime";
import { HttpAgent } from "@ag-ui/client";

const runtime = new CopilotRuntime({
  agents: {
    // name used by the frontend hook
    analysis_agent: new HttpAgent({ url: "http://localhost:8000" }), // FastAPI base
  },
});
const serviceAdapter = new ExperimentalEmptyAdapter();

export async function POST(req: NextRequest) {
  const { handleRequest } = copilotRuntimeNextJSAppRouterEndpoint({
    runtime,
    serviceAdapter,
    endpoint: "/api/copilotkit",
  });
  return handleRequest(req);
}
```

This exposes a **single endpoint** the React app uses to reach your backend agent via AG-UI; the `HttpAgent` bridges to FastAPI.
**Ref:** docs.copilotkit.ai

### 3.3 Wrap the app with CopilotKit provider

```tsx
// app/layout.tsx
import { CopilotKit } from "@copilotkit/react-core";

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <CopilotKit runtimeUrl="/api/copilotkit" agent="analysis_agent">
          {children}
        </CopilotKit>
      </body>
    </html>
  );
}
```

### 3.4 Bind the dashboard to shared state

Replace your static constants (`econ`, `flows`, `synthesis`) with `agentState` from `useCoAgent`. The rest of your UI (cards, tables, progress bars) remains the same — it will **live-update** as deltas arrive.
**Ref:** docs.copilotkit.ai

```tsx
// app/(analysis)/page.tsx
"use client";
import { useCoAgent } from "@copilotkit/react-core";
import USMacroFlowShareable from "@/components/USMacroFlowShareable";
import { RunConsole } from "@/components/RunConsole";

export default function Page() {
  const { state: agentState } = useCoAgent({
    name: "analysis_agent",
    initialState: {}, // will be replaced by STATE_SNAPSHOT
  });

  return (
    <div className="grid gap-6 lg:grid-cols-[1fr_1fr] p-6 bg-gray-50">
      <div className="space-y-6">
        <USMacroFlowShareable agentState={agentState} />
      </div>
      <div className="space-y-6">
        <RunConsole />
      </div>
    </div>
  );
}
```

### 3.5 Trigger a run

**Simplest:** Start the run on page mount by POSTing to your FastAPI endpoint (it streams immediately; CopilotKit will attach to the stream).

```tsx
useEffect(() => {
  fetch("http://localhost:8000/analysis-run", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({}),
  });
}, []);
```

**Alternative (fully proxied):** POST to `/api/copilotkit` with agent metadata; CopilotKit will proxy to the backend agent defined in `HttpAgent`. Choose the approach that matches your agent launcher; both are AG-UI native.
**Ref:** docs.copilotkit.ai

---

## 4) Run Console component (live transcript)

```tsx
// components/RunConsole.tsx
"use client";
import { useEffect, useMemo, useRef } from "react";
import { useCoAgent } from "@copilotkit/react-core";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";
import { Loader2, CheckCircle2 } from "lucide-react";

export function RunConsole() {
  const { state: s } = useCoAgent({ name: "analysis_agent", initialState: {} });
  const endRef = useRef<HTMLDivElement>(null);
  useEffect(() => { endRef.current?.scrollIntoView({ behavior: "smooth" }); }, [s?.console?.length]);

  const econLogs  = useMemo(() => (s?.console||[]).filter((e:any)=>e.stage==="econ"), [s]);
  const flowLogs  = useMemo(() => (s?.console||[]).filter((e:any)=>e.stage==="flows"), [s]);
  const synthLogs = useMemo(() => (s?.console||[]).filter((e:any)=>e.stage==="synthesis"), [s]);

  function StageHeader({ stage, label }:{stage:"econ"|"flows"|"synthesis";label:string}) {
    const st = s?.stages?.[stage]?.status;
    return (
      <div className="flex items-center gap-2">
        {st==="running" && <Loader2 className="h-4 w-4 animate-spin" />}
        {st==="done" && <CheckCircle2 className="h-4 w-4" />}
        <span className="font-medium">{label} {st ? `• ${st}` : ""}</span>
        {(s?.current_tools||[]).filter((t:any)=>t.stage===stage).map((t:any,i:number)=>(
          <Badge key={i} variant="secondary">Calling {t.name}</Badge>
        ))}
      </div>
    );
  }

  const List = ({items}:{items:any[]}) => (
    <ul className="mt-2 space-y-1 text-sm">
      {items.map((e,i)=> <li key={i}>• {e.text}</li>)}
    </ul>
  );

  return (
    <Card className="rounded-2xl">
      <CardHeader><CardTitle>Run Console</CardTitle></CardHeader>
      <CardContent>
        <div>
          <StageHeader stage="econ" label="Economic Analysis" />
          <List items={econLogs} />
        </div>
        <Separator className="my-3" />
        <div>
          <StageHeader stage="flows" label="Flow Analysis" />
          <List items={flowLogs} />
        </div>
        <Separator className="my-3" />
        <div>
          <StageHeader stage="synthesis" label="Synthesis" />
          <List items={synthLogs} />
        </div>
        <div ref={endRef} />
      </CardContent>
    </Card>
  );
}
```

---

## 5) Mapping your example UI

In your `USMacroFlowShareable` component, replace constant imports with props (`agentState`) and guard on existence:

```tsx
// components/USMacroFlowShareable.tsx (simplified excerpt)
export default function USMacroFlowShareable({ agentState }: { agentState: any }) {
  const econ = agentState?.econ;
  const flows = agentState?.flows || [];
  const synthesis = agentState?.synthesis;
  const weights = agentState?.weights || { econ:0.5, flows:0.5 };
  const run_id = agentState?.run_id;
  const as_of = agentState?.as_of;
  const exec_seconds = agentState?.exec_seconds;

  // keep your cards/tabs, just replace references to constants with the above
  // e.g. synthesis?.final_score, econ?.growth, flows.map(...)
}
```

**Binding works** because AG-UI sends an initial `STATE_SNAPSHOT` and then `STATE_DELTA` patches; CopilotKit applies patches so your `agentState` reflects the latest without any custom reducer.
**Ref:** docs.copilotkit.ai (+1)

---

## 6) End-to-end test checklist

* Start backend: `uvicorn app:app --reload --port 8000`
* Start Next.js: `pnpm dev` (assumes App Router).
* Open the page. Verify:

  * Run kicks off (either on mount or “Start” button).
  * Cards/tabs render placeholders, then populate **econ → flows → synthesis**.
  * **Run Console** shows:

    * “Economic Analysis Running”
    * “• The user wants to understand the general economic state of US”
    * “• Calling get_some_some [US,-6m]”
    * …
    * “• Here is the detailed result of my Analysis”
  * Final `exec_seconds` appears; stream closes.

---

## 7) Production-ready notes

* **Reconnect/keep-alive:** SSE lines can include periodic comments (`: ping\n\n`) if you need keep-alive.
* **Backpressure:** `asyncio.Queue` + `wait_for` keeps the stream responsive.
* **Error reporting:** Emit `{"type":"ERROR","payload":{...}}` and set `/stages/<stage>/status = "error"` with a console line. (AG-UI documents custom/lifecycle events and how clients should handle them.)
  **Ref:** docs.ag-ui.com
* **Extensibility:** You can stream `TEXT_MESSAGE_CONTENT` for token-wise narration, and `TOOL_CALL_START/END` for UX flourishes; the Run Console already reflects tool calls.
  **Ref:** copilotkit.ai

---

## 8) File tree (reference)

```
backend/
  app.py
  events.py
  telemetry.py
  models.py

frontend/
  app/api/copilotkit/route.ts
  app/(analysis)/page.tsx
  components/RunConsole.tsx
  components/USMacroFlowShareable.tsx   # your existing UI adapted to agentState
  components/ui/...                     # your shadcn/ui components
```

---

## 9) Why this is “native-first”

* **AG-UI protocol & events** (not custom shapes).
  docs.ag-ui.com
* **JSON Patch deltas** after a **single snapshot** (no redundant payloads).
  docs.ag-ui.com
* **CopilotKit `useCoAgent` shared state** (no shadow stores).
  docs.copilotkit.ai
* **HttpAgent + runtime endpoint** (no bespoke gateway code).
  docs.copilotkit.ai

---

## 10) References

* **AG-UI State & Deltas:** snapshot + RFC-6902 patches; apply in order.
  docs.ag-ui.com (+1)
* **AG-UI Events:** types, streaming model.
  docs.ag-ui.com
* **CopilotKit `useCoAgent`:** shared state hook.
  docs.copilotkit.ai
* **CopilotKit quickstart & runtime endpoint (Next.js).**
  docs.copilotkit.ai
* **CopilotKit intro/site (agentic app stack; AG-UI bridge).**
  docs.copilotkit.ai (+1)
* **AG-UI blog explainer** (text/tool/state events; native streaming).
  copilotkit.ai
* **“Build a frontend for agents with AG-UI” guide** (CopilotKit blog).
  copilotkit.ai

---

### Optional: Direct EventSource fallback (no CopilotKit)

If you ever want to test the raw stream, you can open it directly:

```tsx
useEffect(() => {
  const es = new EventSource("http://localhost:8000/analysis-run", { withCredentials: false });
  es.onmessage = (ev) => {
    const evt = JSON.parse(ev.data);
    // handle STATE_SNAPSHOT / STATE_DELTA manually (apply JSON Patch)
  };
  return () => es.close();
}, []);
```

CopilotKit already does this for you while also maintaining shared state and agent lifecycle, so prefer the main path above.
**Ref:** docs.copilotkit.ai
