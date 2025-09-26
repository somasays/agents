"""Data models and schemas for investment flow analysis."""

from datetime import datetime
from typing import List, Literal, Optional
from pydantic import BaseModel, Field
from uuid import uuid4


class Provenance(BaseModel):
    """Data lineage and source tracking."""

    source: str = Field(..., description="Data source identifier (e.g., 'FRED: GDPC1')")
    retrieved_at: datetime = Field(
        default_factory=datetime.now, description="Timestamp when data was retrieved"
    )
    method: Literal["FRED_API", "ALPHA_VANTAGE", "YFINANCE", "EXA", "COMPUTED"] = Field(
        ..., description="Method used to retrieve data"
    )
    url: Optional[str] = Field(None, description="Source URL if applicable")


class EconRow(BaseModel):
    """Economic indicator data row."""

    region: str = Field(..., description="Geographic region (e.g., 'US', 'Europe', 'Asia')")
    asset_type: Literal["Equity", "Bonds", "Real Estate", "Alternatives"] = Field(
        ..., description="Asset class"
    )
    growth: float = Field(..., ge=0, le=100, description="Growth score (0-100)")
    policy: float = Field(..., ge=0, le=100, description="Policy stance score (0-100)")
    valuation: float = Field(..., ge=0, le=100, description="Valuation score (0-100)")
    score: float = Field(..., ge=0, le=100, description="Overall economic score (0-100)")
    meta: Provenance = Field(..., description="Data provenance")


class FlowRow(BaseModel):
    """Fund flow data row."""

    region: str = Field(..., description="Geographic region")
    product_type: Literal["Equities", "Bonds", "Property", "Alternatives"] = Field(
        ..., description="Product category"
    )
    net_flows_6m: float = Field(..., description="6-month net flows in billions")
    momentum: Literal[-1, 0, 1] = Field(
        ..., description="Momentum direction (-1: negative, 0: neutral, 1: positive)"
    )
    strategy_tags: List[str] = Field(
        default_factory=list,
        description="Investment strategy tags (e.g., 'growth', 'value', 'income')",
    )
    score: float = Field(..., ge=0, le=100, description="Flow strength score (0-100)")
    meta: Provenance = Field(..., description="Data provenance")


class SynthesisRow(BaseModel):
    """Synthesized investment recommendation."""

    region: str = Field(..., description="Geographic region")
    bucket: Literal["Equity", "Bonds", "Property", "Alternatives"] = Field(
        ..., description="Asset bucket"
    )
    econ_score: Optional[float] = Field(
        None, ge=0, le=100, description="Economic component score"
    )
    flow_score: Optional[float] = Field(None, ge=0, le=100, description="Flow component score")
    final_score: float = Field(..., ge=0, le=100, description="Weighted final score (0-100)")
    approach: Literal["growth", "income", "passive", "hedged", "quality", "duration"] = Field(
        ..., description="Recommended investment approach"
    )
    why: List[str] = Field(
        ..., min_items=1, max_items=5, description="Key reasons for recommendation"
    )
    meta: List[Provenance] = Field(..., description="Combined provenance from sources")


class RiskCell(BaseModel):
    """Risk assessment cell."""

    factor: Literal["Currency", "Politics", "Liquidity", "Correlation"] = Field(
        ..., description="Risk factor"
    )
    region: str = Field(..., description="Geographic region")
    value: float = Field(..., ge=0, le=100, description="Risk level (0-100, 100 = highest risk)")
    meta: Provenance = Field(..., description="Data provenance")


class WorkflowInput(BaseModel):
    """Input parameters for investment workflow."""

    regions: List[str] = Field(
        default=["US", "Europe", "Asia"],
        min_items=1,
        description="Regions to analyze",
    )
    asset_types: List[str] = Field(
        default=["Equity", "Bonds", "Real Estate", "Alternatives"],
        min_items=1,
        description="Asset types to analyze",
    )
    weights: dict = Field(
        default={"econ": 0.3, "flows": 0.7},
        description="Weights for economic vs flow signals",
    )
    toggles: dict = Field(
        default={"econOnly": False, "flowsOnly": False},
        description="Override toggles for analysis",
    )
    scenario: Literal["None", "Recession", "PolicyChange", "GeoShock"] = Field(
        default="None", description="Scenario to apply"
    )
    lookback_months: int = Field(default=6, ge=1, le=24, description="Historical lookback period")


# Simplified models without Field descriptions for OpenAI compatibility
class SimpleProvenance(BaseModel):
    """Simple provenance without Field descriptions."""
    source: str
    retrieved_at: datetime
    method: Literal["FRED_API", "ALPHA_VANTAGE", "YFINANCE", "EXA", "COMPUTED"]
    url: Optional[str] = None


class SimpleEconRow(BaseModel):
    """Simplified economic row without Field descriptions."""
    region: str
    asset_type: Literal["Equity", "Bonds", "Real Estate", "Alternatives"]
    growth: float
    policy: float
    valuation: float
    score: float
    meta: SimpleProvenance


class SimpleFlowRow(BaseModel):
    """Simplified flow row without Field descriptions."""
    region: str
    product_type: Literal["Equities", "Bonds", "Property", "Alternatives"]
    net_flows_6m: float
    momentum: Literal[-1, 0, 1]
    strategy_tags: List[str]
    score: float
    meta: SimpleProvenance


class SimpleSynthesisRow(BaseModel):
    """Simplified synthesis row without Field descriptions."""
    region: str
    bucket: Literal["Equity", "Bonds", "Property", "Alternatives"]
    econ_score: Optional[float] = None
    flow_score: Optional[float] = None
    final_score: float
    approach: Literal["growth", "income", "passive", "hedged", "quality", "duration"]
    why: List[str]
    meta: List[SimpleProvenance]


# Output schemas for agents (wrapping lists for Agno v2)
class EconRowList(BaseModel):
    """Wrapper for list of EconRow objects for Agno output schema."""
    rows: List[SimpleEconRow]


class FlowRowList(BaseModel):
    """Wrapper for list of FlowRow objects for Agno output schema."""
    rows: List[SimpleFlowRow]


class SynthesisRowList(BaseModel):
    """Wrapper for list of SynthesisRow objects for Agno output schema."""
    rows: List[SimpleSynthesisRow]


class Agent1Output(BaseModel):
    """Complete output from investment analysis workflow."""

    econ_table: List[SimpleEconRow] = Field(..., description="Economic analysis results")
    flow_table: List[SimpleFlowRow] = Field(..., description="Fund flow analysis results")
    synthesis_table: List[SimpleSynthesisRow] = Field(..., description="Synthesized recommendations")
    risk_matrix: List[RiskCell] = Field(default_factory=list, description="Risk assessment")
    weights: dict = Field(..., description="Applied weights")
    toggles: dict = Field(..., description="Applied toggles")
    scenario: str = Field(..., description="Applied scenario")
    run_id: str = Field(default_factory=lambda: str(uuid4()), description="Unique run identifier")
    as_of: datetime = Field(default_factory=datetime.now, description="Analysis timestamp")
    execution_time_seconds: Optional[float] = Field(None, description="Total execution time")


class ToolResponse(BaseModel):
    """Standardized response from tool calls."""

    success: bool = Field(..., description="Whether the tool call succeeded")
    data: Optional[dict] = Field(None, description="Response data")
    error: Optional[str] = Field(None, description="Error message if failed")
    provenance: Optional[Provenance] = Field(None, description="Data provenance")