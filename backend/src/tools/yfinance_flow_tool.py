"""Yahoo Finance tool wrapper for fetching fund flow data - drop-in replacement for AlphaVantage."""

from datetime import datetime, timedelta
from typing import Dict, List, Optional

import yfinance as yf
from agno.tools.toolkit import Toolkit

from src.config.settings import get_settings
from src.schemas.models import Provenance, ToolResponse
from src.utils.logging import get_logger, log_tool_call, log_tool_result

logger = get_logger(__name__)


class YFinanceFlowTool(Toolkit):
    """
    Tool for fetching fund flow and ETF data from Yahoo Finance.
    Drop-in replacement for AlphaVantageTool with no rate limits.
    """

    def __init__(self):
        """Initialize Yahoo Finance flow tool."""
        tools = [
            self.get_fund_flows,
            self.get_etf_data,
        ]

        super().__init__(
            name="YFinanceFlowTool",
            tools=tools,
            instructions="Tool for fetching fund flow and ETF data from Yahoo Finance",
        )

    async def get_fund_flows(
        self, region: str, asset_type: str, lookback_months: int = 6
    ) -> ToolResponse:
        """
        Fetch fund flow data for a specific region and asset type.

        Args:
            region: Geographic region (e.g., 'US', 'Europe', 'Asia')
            asset_type: Asset type (e.g., 'Equities', 'Bonds', 'Property')
            lookback_months: Number of months to look back

        Returns:
            ToolResponse with fund flow data
        """
        context = log_tool_call(
            "yfinance_flows",
            {"region": region, "asset_type": asset_type, "lookback_months": lookback_months}
        )

        etf_mapping = {
            ("US", "Equities"): ["SPY", "QQQ", "IWM"],
            ("US", "Bonds"): ["AGG", "TLT", "HYG"],
            ("US", "Property"): ["VNQ", "IYR", "XLRE"],
            ("Europe", "Equities"): ["FEZ", "EZU", "VGK"],
            ("Europe", "Bonds"): ["BNDX", "IGOV", "IBND"],
            ("Asia", "Equities"): ["EWJ", "FXI", "EWT"],
            ("Asia", "Bonds"): ["CEMB", "EMB", "PCY"],
        }

        key = (region, asset_type)
        if key not in etf_mapping:
            etfs = ["GLD", "SLV", "DBC"]
        else:
            etfs = etf_mapping[key]

        try:
            flow_data = []
            end_date = datetime.now()
            start_date = end_date - timedelta(days=lookback_months * 30)

            for symbol in etfs:
                try:
                    ticker = yf.Ticker(symbol)
                    hist = ticker.history(start=start_date, end=end_date)

                    if not hist.empty and len(hist) > 1:
                        volumes = hist['Volume'].values
                        closes = hist['Close'].values

                        price_changes = []
                        for i in range(1, len(closes)):
                            if closes[i-1] > 0:
                                price_changes.append((closes[i] - closes[i-1]) / closes[i-1])

                        avg_volume = volumes.mean() if len(volumes) > 0 else 0
                        avg_price_change = sum(price_changes) / len(price_changes) if price_changes else 0

                        net_flow_proxy = avg_volume * avg_price_change * 1000000 / 1000000000

                        flow_data.append({
                            "symbol": symbol,
                            "volume": float(avg_volume),
                            "price_change": float(avg_price_change),
                            "net_flow_proxy": float(net_flow_proxy),
                            "momentum": 1 if avg_price_change > 0.01 else (-1 if avg_price_change < -0.01 else 0),
                        })
                except Exception as e:
                    logger.warning(f"Failed to fetch data for {symbol}: {str(e)}")
                    continue

            if flow_data:
                total_net_flows = sum(f["net_flow_proxy"] for f in flow_data)
                avg_momentum = sum(f["momentum"] for f in flow_data) / len(flow_data)

                provenance = Provenance(
                    source=f"Yahoo Finance: {region}/{asset_type} (ETF proxy flows: {', '.join([f['symbol'] for f in flow_data])})",
                    retrieved_at=datetime.now(),
                    method="YFINANCE",
                    url="https://finance.yahoo.com",
                )

                result = {
                    "region": region,
                    "asset_type": asset_type,
                    "net_flows_6m": total_net_flows,
                    "momentum": 1 if avg_momentum > 0.3 else (-1 if avg_momentum < -0.3 else 0),
                    "etf_data": flow_data,
                    "provenance": provenance.model_dump(),
                }

                log_tool_result(context, True, result=result)
                return ToolResponse(success=True, data=result, provenance=provenance)
            else:
                raise ValueError("No flow data retrieved from Yahoo Finance")

        except Exception as e:
            error_msg = f"Failed to fetch Yahoo Finance data: {str(e)}"
            logger.error(error_msg, exc_info=True)
            log_tool_result(context, False, error=error_msg)
            return ToolResponse(success=False, error=error_msg)

    async def get_etf_data(self, symbol: str) -> ToolResponse:
        """
        Fetch detailed ETF data for a specific symbol.

        Args:
            symbol: ETF ticker symbol

        Returns:
            ToolResponse with ETF data
        """
        context = log_tool_call("yfinance_etf", {"symbol": symbol})

        try:
            ticker = yf.Ticker(symbol)

            info = ticker.info
            hist = ticker.history(period="3mo")

            time_series = {}
            if not hist.empty:
                for date, row in hist.iterrows():
                    time_series[date.strftime('%Y-%m-%d')] = {
                        '1. open': float(row['Open']),
                        '2. high': float(row['High']),
                        '3. low': float(row['Low']),
                        '4. close': float(row['Close']),
                        '5. volume': float(row['Volume'])
                    }

            provenance = Provenance(
                source=f"Yahoo Finance: {symbol}",
                retrieved_at=datetime.now(),
                method="YFINANCE",
                url=f"https://finance.yahoo.com/quote/{symbol}",
            )

            result = {
                "symbol": symbol,
                "overview": {
                    "name": info.get("longName", symbol),
                    "category": info.get("category", ""),
                    "totalAssets": info.get("totalAssets", 0),
                    "ytdReturn": info.get("ytdReturn", 0),
                },
                "time_series": time_series,
                "provenance": provenance.model_dump(),
            }

            log_tool_result(context, True, result=result)
            return ToolResponse(success=True, data=result, provenance=provenance)

        except Exception as e:
            error_msg = f"Failed to fetch ETF data for {symbol}: {str(e)}"
            logger.error(error_msg, exc_info=True)
            log_tool_result(context, False, error=error_msg)
            return ToolResponse(success=False, error=error_msg)

    def calculate_flow_score(self, net_flows: float, momentum: int) -> float:
        """
        Calculate flow score from net flows and momentum.

        Args:
            net_flows: Net flows in billions
            momentum: Momentum indicator (-1, 0, 1)

        Returns:
            Flow score (0-100)
        """
        base_score = max(0, min(100, (net_flows + 10) * 100 / 20))
        momentum_adjustment = momentum * 10
        return max(0, min(100, base_score + momentum_adjustment))