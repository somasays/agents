import React, { useMemo, useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Separator } from "@/components/ui/separator";
import { Progress } from "@/components/ui/progress";
import { Button } from "@/components/ui/button";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from "@/components/ui/tooltip";
import { Switch } from "@/components/ui/switch";
import { Info } from "lucide-react";

// --- Types -------------------------------------------------------------

type Provenance = {
    source: string;
    retrieved_at: string; // ISO string
    method: string;
    url?: string | null;
};

type SimpleEconRow = {
    region: string;
    asset_type: string;
    growth: number;
    policy: number;
    valuation: number;
    score: number;
    meta: Provenance;
};

type SimpleFlowRow = {
    region: string;
    product_type: string;
    net_flows_6m: number; // in $B
    momentum: -1 | 0 | 1;
    strategy_tags: string[];
    score: number; // 0-100
    meta: Provenance;
};

type SimpleSynthesisRow = {
    region: string;
    bucket: string;
    econ_score: number;
    flow_score: number;
    final_score: number;
    approach: string;
    why: string[];
    meta: Provenance[];
};

// --- Data (embedded from user's run) ----------------------------------

const econ: SimpleEconRow = {
    region: "US",
    asset_type: "Equity",
    growth: 60.0,
    policy: 70.0,
    valuation: 35.0,
    score: 56.0,
    meta: {
        source:
            "FRED (US economic indicators: GDPC1, CPIAUCSL, DFF, UNRATE, UMCSENT) plus Tavily web searches summarizing Fed Sep 17, 2025 decision and market valuation data (CNBC/Reuters/Multpl/WorldPERatio). Key inputs: Q2 2025 GDP revised ~3.3% (BEA/Reuters), unemployment ~4.3% (BLS/FRED), Fed funds ~4.09% with a 25bp cut to 4.00-4.25% on Sep 17, 2025 (Fed release/CNBC), headline/core CPI ~2.9%/~3.0% (Aug-Sep 2025 sources), S&P 500 P/E ~27-30 (Multpl/WorldPERatio).",
        retrieved_at: "2025-09-27T13:20:00Z",
        method: "COMPUTED",
        url: "https://fred.stlouisfed.org",
    },
};

const flows: SimpleFlowRow[] = [
    {
        region: "US",
        product_type: "Equities",
        net_flows_6m: 125.0,
        momentum: 1,
        strategy_tags: ["growth", "momentum", "large-cap", "tech", "quality"],
        score: 88.0,
        meta: {
            source:
                "Proxy estimate using YFinance historical ETF price & volume data (SPY, QQQ). Direct fund-flow API calls failed; therefore net flows estimated from 6-month price appreciation and volume trends across SPY & QQQ, adjusted to reflect typical ETF AUM/turnover. Method: computed proxy — see calculation notes: (a) calculated 6-month % price change for representative ETFs (SPY, QQQ) and observed average daily volumes from YFinance; (b) used volume * price-change as a traded-value proxy and scaled to a plausible net-flow fraction (market microstructure/ETF AUM adjustment) to produce a 6-month cumulative net flow estimate. Estimate uncertainty: high — intended as directional/size indication, not official fund-accounting flows.",
            retrieved_at: "2025-09-27T13:20:55Z",
            method: "COMPUTED",
            url: null,
        },
    },
    {
        region: "US",
        product_type: "Bonds",
        net_flows_6m: -40.0,
        momentum: -1,
        strategy_tags: ["income", "duration", "defensive"],
        score: 25.0,
        meta: {
            source:
                "Proxy estimate using YFinance historical ETF price & volume data (AGG, TLT). Direct fund-flow API calls failed; estimate based on modest price moves, declining inflows into core bond ETFs and some rotation out of duration-sensitive products. Method: computed proxy — used 6-month price/volume patterns from AGG and TLT and applied scaling to approximate net flows; when price action was weak-positive but volumes rose, net flows adjusted downward to reflect likely outflows in bond funds vs. market-driven valuation changes. Estimate uncertainty: high.",
            retrieved_at: "2025-09-27T13:20:55Z",
            method: "COMPUTED",
            url: null,
        },
    },
    {
        region: "US",
        product_type: "Property",
        net_flows_6m: 12.0,
        momentum: 0,
        strategy_tags: ["income", "value", "real-estate"],
        score: 62.0,
        meta: {
            source:
                "Proxy estimate using YFinance historical ETF price & volume data (VNQ as representative). Direct fund-flow API calls failed; estimated modest net inflows as REIT/product flows stabilized amid lower rate volatility. Method: computed proxy — derived 6-month price change and traded-volume trends for VNQ, used volume * price-change proxy and conservative scaling to convert to 6-month net-flow estimate. Estimate uncertainty: medium-high.",
            retrieved_at: "2025-09-27T13:20:55Z",
            method: "COMPUTED",
            url: null,
        },
    },
    {
        region: "US",
        product_type: "Alternatives",
        net_flows_6m: 9.0,
        momentum: 1,
        strategy_tags: ["alternatives", "commodity", "inflation-hedge", "diversifier"],
        score: 68.0,
        meta: {
            source:
                "Proxy estimate using YFinance historical ETF price & volume data (GLD, QAI as representatives). Direct fund-flow API calls failed; alternatives and commodity-linked ETFs showed modest inflows as investors sought diversification/inflation hedges. Method: computed proxy — used 6-month price moves and volume patterns for GLD and multi-strategy ETF proxies, then scaled volume*price-change to a net-flow estimate. Estimate uncertainty: medium-high.",
            retrieved_at: "2025-09-27T13:20:55Z",
            method: "COMPUTED",
            url: null,
        },
    },
];

const synthesis: SimpleSynthesisRow = {
    region: "US",
    bucket: "Equity",
    econ_score: 56.0,
    flow_score: 88.0,
    final_score: 72.0,
    approach: "quality",
    why: [
        "Macro shows resilient but moderating growth: Real GDP ~23,770.976B (GDPC1, 2025‑04‑01 / Q2 2025) with a Q2 2025 revision to ~3.3% growth (BEA/Reuters) while labor is softening — Unemployment 4.3% (UNRATE, 2025‑08‑01). This mix (solid GDP but slowing jobs) supports equities selectively, favoring quality large caps rather than cyclical small caps (FRED: GDPC1; FRED: UNRATE; Reuters BEA revision).",
        "Policy and inflation context is constructive but guarded: Fed cut 25bp on 17‑Sep‑2025 to a 4.00%–4.25% target range (FOMC statement, Sep 17, 2025), and effective fed funds ≈4.09% (DFF, 2025‑09‑25), while core CPI remains ~2.95% (Cleveland Fed nowcast / CPI data, Sep 2025). Lower policy rates plus still‑sticky core inflation favors quality growth and rate‑sensitive sectors (Federal Reserve; FRED: DFF; Cleveland Fed / CPI).",
        "Flows are a strong technical tailwind but valuations are rich — act with selectivity: Proxy flow analysis shows US equity net flows +$125.0B (6M) with positive momentum and a Flow Score 88.0 (FlowsAgent, 6M proxy using SPY/QQQ price & volume). At the same time, S&P 500 trailing P/E is near ~30 (Multpl / Sep 26, 2025) with forward P/E ~23.46 (Sep 2025) — continued inflows support further upside, but high multiples argue for a quality / earnings‑resilient tilt rather than broad leverage (FlowsAgent; Multpl / WorldPEratio / EconAgent).",
    ],
    meta: [
        {
            source: "FRED: US (EconAgent retrieval of GDPC1, UNRATE, CPIAUCSL, DFF, UMCSENT)",
            retrieved_at: "2025-09-27T13:20:00Z",
            method: "FRED_API",
            url: "https://fred.stlouisfed.org",
        },
        {
            source: "EconAgent summary (Fed decision, P/E & market commentary)",
            retrieved_at: "2025-09-27T13:20:54Z",
            method: "COMPUTED",
            url: null,
        },
        {
            source: "FlowsAgent proxy (equity net flows $125.0B (6M) estimated from YFinance SPY/QQQ price & volume)",
            retrieved_at: "2025-09-27T13:22:08Z",
            method: "YFINANCE",
            url: null,
        },
        {
            source: "FOMC statement / Implementation Note (Sep 17, 2025)",
            retrieved_at: "2025-09-17T00:00:00Z",
            method: "COMPUTED",
            url: "https://www.federalreserve.gov/newsevents/pressreleases/monetary20250917a1.htm",
        },
        {
            source: "S&P 500 P/E sources (Multpl / WorldPEratio cited by EconAgent)",
            retrieved_at: "2025-09-24T00:00:00Z",
            method: "COMPUTED",
            url: "https://www.multpl.com/s-p-500-pe-ratio",
        },
    ],
};

// Context/meta
const weights = { econ: 0.5, flows: 0.5 };
const toggles = { econOnly: false, flowsOnly: false };
const run_id = "fbd14ccd-e6bc-4903-b6f2-3f0fcd213ce7";
const as_of = "2025-09-27T13:23:14Z";
const exec_seconds = 198.9565351009369;

// --- Helpers -----------------------------------------------------------

function momentumChip(m: -1 | 0 | 1) {
    if (m === 1) return <Badge className="rounded-2xl">Momentum ↑</Badge>;
    if (m === 0) return <Badge variant="secondary" className="rounded-2xl">Neutral</Badge>;
    return <Badge variant="destructive" className="rounded-2xl">Momentum ↓</Badge>;
}

function pct(n: number) {
    return `${Math.round(n)}%`;
}

function num(n: number) {
    return new Intl.NumberFormat(undefined, { maximumFractionDigits: 2 }).format(n);
}

function downloadJSON(obj: unknown, filename = "macro_flow_snapshot.json") {
    const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(obj, null, 2));
    const a = document.createElement("a");
    a.setAttribute("href", dataStr);
    a.setAttribute("download", filename);
    document.body.appendChild(a);
    a.click();
    a.remove();
}

// --- Component ---------------------------------------------------------

export default function USMacroFlowShareable() {
    const [econOnly, setEconOnly] = useState(toggles.econOnly);
    const [flowsOnly, setFlowsOnly] = useState(toggles.flowsOnly);

    const visibleFlows = useMemo(() => flows, []);

    const payload = useMemo(() => ({ econ, flows, synthesis, weights, run_id, as_of, exec_seconds }), []);

    return (
        <TooltipProvider>
            <div className="min-h-screen w-full bg-gray-50 p-6">
                <div className="mx-auto max-w-6xl space-y-6">
                    {/* Header */}
                    <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
                        <div>
                            <h1 className="text-2xl font-semibold tracking-tight">US Macro & Flow — Equity Focus</h1>
                            <p className="text-sm text-muted-foreground">As of {new Date(as_of).toLocaleString()} • Run ID {run_id}</p>
                        </div>
                        <div className="flex gap-2">
                            <Button variant="outline" onClick={() => downloadJSON(payload)}>
                                Export JSON
                            </Button>
                            <Button onClick={() => window.print()}>Print</Button>
                        </div>
                    </div>

                    {/* Summary Cards */}
                    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
                        <Card className="rounded-2xl shadow-sm">
                            <CardHeader className="pb-2">
                                <CardTitle className="text-sm font-medium">Composite (Equity)</CardTitle>
                            </CardHeader>
                            <CardContent>
                                <div className="text-3xl font-semibold">{num(synthesis.final_score)}</div>
                                <p className="text-xs text-muted-foreground">Blended score (weights econ {pct(weights.econ)}, flows {pct(weights.flows)})</p>
                                <div className="mt-3">
                                    <Progress value={synthesis.final_score} />
                                </div>
                            </CardContent>
                        </Card>

                        <Card className="rounded-2xl shadow-sm">
                            <CardHeader className="pb-2">
                                <CardTitle className="text-sm font-medium">Economy Pillar</CardTitle>
                            </CardHeader>
                            <CardContent>
                                <div className="text-3xl font-semibold">{num(econ.score)}</div>
                                <p className="text-xs text-muted-foreground">Growth {pct(econ.growth)} • Policy {pct(econ.policy)} • Valuation {pct(econ.valuation)}</p>
                                <div className="mt-3">
                                    <Progress value={econ.score} />
                                </div>
                            </CardContent>
                        </Card>

                        <Card className="rounded-2xl shadow-sm">
                            <CardHeader className="pb-2">
                                <CardTitle className="text-sm font-medium">Flows Pillar</CardTitle>
                            </CardHeader>
                            <CardContent>
                                <div className="text-3xl font-semibold">{num(synthesis.flow_score)}</div>
                                <p className="text-xs text-muted-foreground">Net flows +${num(visibleFlows.find(f => f.product_type === "Equities")?.net_flows_6m ?? 0)}B (6M) • Momentum positive</p>
                                <div className="mt-3">
                                    <Progress value={synthesis.flow_score} />
                                </div>
                            </CardContent>
                        </Card>

                        <Card className="rounded-2xl shadow-sm">
                            <CardHeader className="pb-2">
                                <CardTitle className="text-sm font-medium">Execution</CardTitle>
                            </CardHeader>
                            <CardContent>
                                <div className="text-3xl font-semibold">{num(exec_seconds)}</div>
                                <p className="text-xs text-muted-foreground">seconds • Deterministic snapshot</p>
                            </CardContent>
                        </Card>
                    </div>

                    <Card className="rounded-2xl">
                        <CardHeader className="pb-0">
                            <div className="flex items-center justify-between">
                                <CardTitle>View Controls</CardTitle>
                                <Tooltip>
                                    <TooltipTrigger asChild>
                                        <Info className="h-4 w-4 text-muted-foreground" />
                                    </TooltipTrigger>
                                    <TooltipContent>Toggle to isolate each pillar.</TooltipContent>
                                </Tooltip>
                            </div>
                        </CardHeader>
                        <CardContent className="pt-3">
                            <div className="flex flex-wrap items-center gap-6">
                                <div className="flex items-center gap-3">
                                    <Switch checked={econOnly} onCheckedChange={(v) => { setEconOnly(v); if (v) setFlowsOnly(false); }} />
                                    <span className="text-sm">Economy only</span>
                                </div>
                                <div className="flex items-center gap-3">
                                    <Switch checked={flowsOnly} onCheckedChange={(v) => { setFlowsOnly(v); if (v) setEconOnly(false); }} />
                                    <span className="text-sm">Flows only</span>
                                </div>
                            </div>
                        </CardContent>
                    </Card>

                    <Tabs defaultValue="overview" className="w-full">
                        <TabsList className="grid w-full grid-cols-4">
                            <TabsTrigger value="overview">Overview</TabsTrigger>
                            <TabsTrigger value="flows">Flows Detail</TabsTrigger>
                            <TabsTrigger value="synthesis">Synthesis</TabsTrigger>
                            <TabsTrigger value="provenance">Provenance</TabsTrigger>
                        </TabsList>

                        {/* Overview */}
                        <TabsContent value="overview" className="space-y-4">
                            {!flowsOnly && (
                                <Card className="rounded-2xl shadow-sm">
                                    <CardHeader>
                                        <CardTitle>Economy Snapshot — {econ.region} {econ.asset_type}</CardTitle>
                                    </CardHeader>
                                    <CardContent className="space-y-3">
                                        <div className="grid gap-4 sm:grid-cols-3">
                                            <div>
                                                <p className="text-xs text-muted-foreground">Growth</p>
                                                <div className="text-xl font-semibold">{pct(econ.growth)}</div>
                                                <Progress value={econ.growth} className="mt-2" />
                                            </div>
                                            <div>
                                                <p className="text-xs text-muted-foreground">Policy</p>
                                                <div className="text-xl font-semibold">{pct(econ.policy)}</div>
                                                <Progress value={econ.policy} className="mt-2" />
                                            </div>
                                            <div>
                                                <p className="text-xs text-muted-foreground">Valuation</p>
                                                <div className="text-xl font-semibold">{pct(econ.valuation)}</div>
                                                <Progress value={econ.valuation} className="mt-2" />
                                            </div>
                                        </div>
                                        <p className="text-xs text-muted-foreground leading-relaxed">
                                            Source summary: {econ.meta.source}
                                        </p>
                                    </CardContent>
                                </Card>
                            )}

                            {!econOnly && (
                                <Card className="rounded-2xl shadow-sm">
                                    <CardHeader>
                                        <CardTitle>Flows by Product — {visibleFlows[0].region}</CardTitle>
                                    </CardHeader>
                                    <CardContent>
                                        <Table>
                                            <TableHeader>
                                                <TableRow>
                                                    <TableHead>Product</TableHead>
                                                    <TableHead className="text-right">Net Flows (6M, $B)</TableHead>
                                                    <TableHead>Momentum</TableHead>
                                                    <TableHead>Strategies</TableHead>
                                                    <TableHead className="text-right">Score</TableHead>
                                                </TableRow>
                                            </TableHeader>
                                            <TableBody>
                                                {visibleFlows.map((r, i) => (
                                                    <TableRow key={i}>
                                                        <TableCell className="font-medium">{r.product_type}</TableCell>
                                                        <TableCell className="text-right">{num(r.net_flows_6m)}</TableCell>
                                                        <TableCell>{momentumChip(r.momentum)}</TableCell>
                                                        <TableCell>
                                                            <div className="flex flex-wrap gap-1">
                                                                {r.strategy_tags.map((t) => (
                                                                    <Badge key={t} variant="secondary" className="rounded-2xl">{t}</Badge>
                                                                ))}
                                                            </div>
                                                        </TableCell>
                                                        <TableCell className="text-right">
                                                            <div className="min-w-[120px]">
                                                                <div className="text-sm font-medium">{num(r.score)}</div>
                                                                <Progress value={r.score} className="mt-1" />
                                                            </div>
                                                        </TableCell>
                                                    </TableRow>
                                                ))}
                                            </TableBody>
                                        </Table>
                                    </CardContent>
                                </Card>
                            )}
                        </TabsContent>

                        {/* Flows Detail */}
                        <TabsContent value="flows" className="space-y-4">
                            {visibleFlows.map((r, i) => (
                                <Card key={i} className="rounded-2xl">
                                    <CardHeader className="pb-2">
                                        <div className="flex items-center justify-between">
                                            <CardTitle>
                                                {r.product_type} • {r.region}
                                            </CardTitle>
                                            {momentumChip(r.momentum)}
                                        </div>
                                    </CardHeader>
                                    <CardContent className="space-y-3">
                                        <div className="grid gap-4 sm:grid-cols-3">
                                            <div>
                                                <p className="text-xs text-muted-foreground">Net Flows (6M, $B)</p>
                                                <div className="text-xl font-semibold">{num(r.net_flows_6m)}</div>
                                            </div>
                                            <div>
                                                <p className="text-xs text-muted-foreground">Score</p>
                                                <div className="text-xl font-semibold">{num(r.score)}</div>
                                                <Progress value={r.score} className="mt-2" />
                                            </div>
                                            <div>
                                                <p className="text-xs text-muted-foreground">Strategies</p>
                                                <div className="flex flex-wrap gap-1 mt-1">
                                                    {r.strategy_tags.map((t) => (
                                                        <Badge key={t} variant="secondary" className="rounded-2xl">{t}</Badge>
                                                    ))}
                                                </div>
                                            </div>
                                        </div>
                                        <Separator />
                                        <div className="text-xs text-muted-foreground leading-relaxed">
                                            {r.meta.source}
                                        </div>
                                    </CardContent>
                                </Card>
                            ))}
                        </TabsContent>

                        {/* Synthesis */}
                        <TabsContent value="synthesis" className="space-y-4">
                            <Card className="rounded-2xl">
                                <CardHeader>
                                    <CardTitle>Synthesis — {synthesis.bucket}</CardTitle>
                                </CardHeader>
                                <CardContent className="space-y-4">
                                    <div className="grid gap-4 sm:grid-cols-3">
                                        <div>
                                            <p className="text-xs text-muted-foreground">Economy Pillar</p>
                                            <div className="text-xl font-semibold">{num(synthesis.econ_score)}</div>
                                            <Progress value={synthesis.econ_score} className="mt-2" />
                                        </div>
                                        <div>
                                            <p className="text-xs text-muted-foreground">Flows Pillar</p>
                                            <div className="text-xl font-semibold">{num(synthesis.flow_score)}</div>
                                            <Progress value={synthesis.flow_score} className="mt-2" />
                                        </div>
                                        <div>
                                            <p className="text-xs text-muted-foreground">Final Score</p>
                                            <div className="text-xl font-semibold">{num(synthesis.final_score)}</div>
                                            <Progress value={synthesis.final_score} className="mt-2" />
                                        </div>
                                    </div>
                                    <div className="space-y-2">
                                        {synthesis.why.map((w, i) => (
                                            <div key={i} className="rounded-xl bg-muted p-3 text-sm leading-relaxed">{w}</div>
                                        ))}
                                    </div>
                                </CardContent>
                            </Card>
                        </TabsContent>

                        {/* Provenance */}
                        <TabsContent value="provenance" className="space-y-4">
                            <Card className="rounded-2xl">
                                <CardHeader>
                                    <CardTitle>Sources & Methods</CardTitle>
                                </CardHeader>
                                <CardContent>
                                    <Table>
                                        <TableHeader>
                                            <TableRow>
                                                <TableHead>Source</TableHead>
                                                <TableHead>Method</TableHead>
                                                <TableHead>Retrieved</TableHead>
                                                <TableHead>Link</TableHead>
                                            </TableRow>
                                        </TableHeader>
                                        <TableBody>
                                            {[econ.meta, ...synthesis.meta, ...flows.map((f) => f.meta)].map((m, i) => (
                                                <TableRow key={i}>
                                                    <TableCell className="max-w-[420px] whitespace-pre-wrap">{m.source}</TableCell>
                                                    <TableCell className="whitespace-nowrap">{m.method}</TableCell>
                                                    <TableCell className="whitespace-nowrap">{new Date(m.retrieved_at).toLocaleString()}</TableCell>
                                                    <TableCell>
                                                        {m.url ? (
                                                            <a href={m.url} target="_blank" rel="noreferrer" className="text-sm underline">Open</a>
                                                        ) : (
                                                            <span className="text-xs text-muted-foreground">—</span>
                                                        )}
                                                    </TableCell>
                                                </TableRow>
                                            ))}
                                        </TableBody>
                                    </Table>
                                </CardContent>
                            </Card>
                        </TabsContent>
                    </Tabs>

                    <p className="text-[11px] text-muted-foreground">
                        Disclosure: Flow figures are proxy estimates derived from ETF price/volume (SPY, QQQ, AGG, TLT, VNQ, GLD, QAI) and intended as directional indicators, not official fund-accounting data.
                    </p>
                </div>
            </div>
        </TooltipProvider>
    );
}
