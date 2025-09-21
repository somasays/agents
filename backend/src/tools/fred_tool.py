"""FRED API tool wrapper for fetching economic indicators."""

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any

from fredapi import Fred
from agno.tools.toolkit import Toolkit

from src.config.settings import get_settings
from src.schemas.models import Provenance, ToolResponse
from src.utils.logging import get_logger, log_tool_call, log_tool_result

logger = get_logger(__name__)


class FredTool(Toolkit):
    """
    Tool for fetching economic data from the Federal Reserve Economic Data (FRED) API.
    """

    def __init__(self):
        """Initialize FRED tool with API configuration."""
        settings = get_settings()
        self.fred = Fred(api_key=settings.fred_api_key)

        # Define tools list for Toolkit
        tools = [
            self.get_economic_indicators,
            self.get_series_data,
        ]

        super().__init__(
            name="FredTool",
            tools=tools,
            instructions="Tool for fetching economic indicators from FRED API",
        )

    async def get_economic_indicators(
        self, region: str, lookback_months: int = 6
    ) -> ToolResponse:
        """
        Fetch economic indicators for a specific region.

        Args:
            region: Geographic region (e.g., 'US', 'Europe', 'Asia')
            lookback_months: Number of months to look back

        Returns:
            ToolResponse with economic indicator data
        """
        context = log_tool_call("fred_economic_indicators", {"region": region, "lookback_months": lookback_months})

        # Map regions to FRED series IDs
        series_mapping = {
            "US": {
                "gdp": "GDPC1",  # Real GDP
                "inflation": "CPIAUCSL",  # CPI
                "interest_rate": "DFF",  # Federal Funds Rate
                "unemployment": "UNRATE",  # Unemployment Rate
                "consumer_confidence": "UMCSENT",  # Consumer Sentiment
            },
            "Europe": {
                "gdp": "CLVMEURSCAB1GQEA19",  # Euro Area GDP
                "inflation": "CP0000EZ19M086NEST",  # Euro Area CPI
                "interest_rate": "ECBDFR",  # ECB Deposit Rate
                "unemployment": "LRHUTTTTEZM156S",  # Euro Area Unemployment
            },
            "Asia": {
                "gdp": "JPNRGDPEXP",  # Japan GDP (as proxy)
                "inflation": "CPALTT01JPM657N",  # Japan CPI
                "interest_rate": "IRSTCB01JPM156N",  # Japan Interest Rate
                "unemployment": "LRHUTTTTJPM156S",  # Japan Unemployment
            },
        }

        if region not in series_mapping:
            error_msg = f"Unsupported region: {region}"
            log_tool_result(context, False, error=error_msg)
            return ToolResponse(success=False, error=error_msg)

        try:
            indicators = {}
            series_ids = series_mapping[region]

            start_date = datetime.now() - timedelta(days=lookback_months * 30)
            end_date = datetime.now()

            for indicator_name, series_id in series_ids.items():
                # Fetch data from FRED using fredapi
                try:
                    data = self.fred.get_series(
                        series_id,
                        observation_start=start_date,
                        observation_end=end_date
                    )

                    if not data.empty:
                        # Get latest observation
                        latest_value = data.iloc[-1]
                        latest_date = data.index[-1]

                        indicators[indicator_name] = {
                            "value": float(latest_value),
                            "date": latest_date.strftime("%Y-%m-%d"),
                            "series_id": series_id,
                        }
                except Exception as e:
                    logger.warning(f"Failed to fetch {series_id}: {str(e)}")
                    continue

            # Create provenance
            provenance = Provenance(
                source=f"FRED: {region}",
                retrieved_at=datetime.now(),
                method="FRED_API",
                url="https://fred.stlouisfed.org",
            )

            result = {
                "region": region,
                "indicators": indicators,
                "provenance": provenance.model_dump(),
            }

            log_tool_result(context, True, result=result)
            return ToolResponse(success=True, data=result, provenance=provenance)

        except Exception as e:
            error_msg = f"Failed to fetch FRED data: {str(e)}"
            logger.error(error_msg, exc_info=True)
            log_tool_result(context, False, error=error_msg)
            return ToolResponse(success=False, error=error_msg)

    async def get_series_data(
        self, series_id: str, start_date: Optional[str] = None, end_date: Optional[str] = None
    ) -> ToolResponse:
        """
        Fetch specific FRED series data.

        Args:
            series_id: FRED series identifier
            start_date: Start date (YYYY-MM-DD format)
            end_date: End date (YYYY-MM-DD format)

        Returns:
            ToolResponse with series data
        """
        context = log_tool_call("fred_series", {"series_id": series_id})

        try:
            # Parse dates if provided
            start = datetime.strptime(start_date, "%Y-%m-%d") if start_date else None
            end = datetime.strptime(end_date, "%Y-%m-%d") if end_date else None

            # Fetch data using fredapi
            data = self.fred.get_series(
                series_id,
                observation_start=start,
                observation_end=end
            )

            # Process observations
            observations = []
            if not data.empty:
                for date, value in data.items():
                    observations.append({
                        "date": date.strftime("%Y-%m-%d"),
                        "value": float(value)
                    })

            provenance = Provenance(
                source=f"FRED: {series_id}",
                retrieved_at=datetime.now(),
                method="FRED_API",
                url=f"https://fred.stlouisfed.org/series/{series_id}",
            )

            result = {
                "series_id": series_id,
                "observations": observations,
                "provenance": provenance.model_dump(),
            }

            log_tool_result(context, True, result=result)
            return ToolResponse(success=True, data=result, provenance=provenance)

        except Exception as e:
            error_msg = f"Failed to fetch series {series_id}: {str(e)}"
            logger.error(error_msg, exc_info=True)
            log_tool_result(context, False, error=error_msg)
            return ToolResponse(success=False, error=error_msg)

    def normalize_indicators(self, raw_data: Dict) -> Dict[str, float]:
        """
        Normalize economic indicators to 0-100 scale.

        Args:
            raw_data: Raw indicator values

        Returns:
            Normalized scores
        """
        # Simple normalization logic - can be enhanced
        normalized = {}

        # GDP growth normalization (assume -5% to 10% range)
        if "gdp" in raw_data:
            gdp_val = raw_data["gdp"]["value"]
            normalized["growth"] = max(0, min(100, (gdp_val + 5) * 100 / 15))

        # Inflation normalization (assume 0% to 10% range, 2% is optimal)
        if "inflation" in raw_data:
            inf_val = raw_data["inflation"]["value"]
            # Closer to 2% is better
            deviation = abs(inf_val - 2.0)
            normalized["policy"] = max(0, 100 - deviation * 20)

        # Interest rate normalization (context-dependent)
        if "interest_rate" in raw_data:
            rate_val = raw_data["interest_rate"]["value"]
            # Normalize 0-10% range
            normalized["valuation"] = max(0, min(100, (10 - rate_val) * 10))

        return normalized