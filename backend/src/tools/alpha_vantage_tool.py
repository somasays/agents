"""Alpha Vantage API tool wrapper for fetching fund flow data."""

from datetime import datetime, timedelta
from typing import Dict, List, Optional

from agno.tools.toolkit import Toolkit
from alpha_vantage.timeseries import TimeSeries
from alpha_vantage.fundamentaldata import FundamentalData

from src.config.settings import get_settings
from src.schemas.models import Provenance, ToolResponse
from src.utils.logging import get_logger, log_tool_call, log_tool_result

logger = get_logger(__name__)


class AlphaVantageTool(Toolkit):
    """
    Tool for fetching fund flow and ETF data from Alpha Vantage API.
    """

    def __init__(self):
        """Initialize Alpha Vantage tool with API configuration."""
        settings = get_settings()
        self.api_key = settings.alpha_vantage_api_key

        # Initialize Alpha Vantage clients
        self.ts = TimeSeries(key=self.api_key, output_format='pandas')
        self.fd = FundamentalData(key=self.api_key, output_format='pandas')

        # Define tools list for Toolkit
        tools = [
            self.get_fund_flows,
            self.get_etf_data,
        ]

        super().__init__(
            name="AlphaVantageTool",
            tools=tools,
            instructions="Tool for fetching fund flow and ETF data from Alpha Vantage",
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
            "alpha_vantage_flows",
            {"region": region, "asset_type": asset_type, "lookback_months": lookback_months}
        )

        # Map region/asset combinations to representative ETF tickers
        etf_mapping = {
            ("US", "Equities"): ["SPY", "QQQ", "IWM"],  # S&P 500, Nasdaq, Russell 2000
            ("US", "Bonds"): ["AGG", "TLT", "HYG"],  # Aggregate, Treasury, High Yield
            ("US", "Property"): ["VNQ", "IYR", "XLRE"],  # REITs
            ("Europe", "Equities"): ["FEZ", "EZU", "VGK"],  # Euro STOXX, EMU, Europe
            ("Europe", "Bonds"): ["BNDX", "IGOV", "IBND"],  # Int'l bonds
            ("Asia", "Equities"): ["EWJ", "FXI", "EWT"],  # Japan, China, Taiwan
            ("Asia", "Bonds"): ["CEMB", "EMB", "PCY"],  # EM bonds
        }

        key = (region, asset_type)
        if key not in etf_mapping:
            # Try with "Alternatives" or provide default
            etfs = ["GLD", "SLV", "DBC"]  # Commodities as alternatives
        else:
            etfs = etf_mapping[key]

        try:
            flow_data = []

            for symbol in etfs:
                try:
                    # Fetch daily time series data using alpha_vantage library
                    data, meta_data = self.ts.get_daily(symbol=symbol, outputsize='compact')

                    if not data.empty:
                        # Get data for lookback period
                        end_date = datetime.now()
                        start_date = end_date - timedelta(days=lookback_months * 30)
                        mask = (data.index >= start_date) & (data.index <= end_date)
                        period_data = data.loc[mask]

                        if len(period_data) > 1:
                            # Calculate metrics
                            volumes = period_data['5. volume'].values
                            closes = period_data['4. close'].values

                            # Calculate price changes
                            price_changes = []
                            for i in range(1, len(closes)):
                                if closes[i-1] > 0:
                                    price_changes.append((closes[i] - closes[i-1]) / closes[i-1])

                            # Calculate flow metrics
                            avg_volume = volumes.mean() if len(volumes) > 0 else 0
                            avg_price_change = sum(price_changes) / len(price_changes) if price_changes else 0

                            # Proxy for net flows: volume * price momentum
                            net_flow_proxy = avg_volume * avg_price_change * 1000000 / 1000000000  # Convert to billions

                            flow_data.append({
                                "symbol": symbol,
                                "volume": avg_volume,
                                "price_change": avg_price_change,
                                "net_flow_proxy": net_flow_proxy,
                                "momentum": 1 if avg_price_change > 0.01 else (-1 if avg_price_change < -0.01 else 0),
                            })
                except Exception as e:
                    logger.warning(f"Failed to fetch data for {symbol}: {str(e)}")
                    continue

            # Aggregate flow data
            if flow_data:
                total_net_flows = sum(f["net_flow_proxy"] for f in flow_data)
                avg_momentum = sum(f["momentum"] for f in flow_data) / len(flow_data)

                provenance = Provenance(
                    source=f"AlphaVantage: {region}/{asset_type}",
                    retrieved_at=datetime.now(),
                    method="ALPHA_VANTAGE",
                    url="https://www.alphavantage.co",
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
                raise ValueError("No flow data retrieved")

        except Exception as e:
            error_msg = f"Failed to fetch Alpha Vantage data: {str(e)}"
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
        context = log_tool_call("alpha_vantage_etf", {"symbol": symbol})

        try:
            # Fetch company overview (if available for ETF)
            try:
                overview, _ = self.fd.get_company_overview(symbol)
                overview_dict = overview.to_dict() if not overview.empty else {}
            except:
                overview_dict = {}

            # Fetch time series data
            data, meta_data = self.ts.get_daily(symbol=symbol, outputsize='compact')

            # Convert pandas dataframe to dict
            time_series = {}
            if not data.empty:
                for date, row in data.iterrows():
                    time_series[date.strftime('%Y-%m-%d')] = {
                        '1. open': row['1. open'],
                        '2. high': row['2. high'],
                        '3. low': row['3. low'],
                        '4. close': row['4. close'],
                        '5. volume': row['5. volume']
                    }

            provenance = Provenance(
                source=f"AlphaVantage: {symbol}",
                retrieved_at=datetime.now(),
                method="ALPHA_VANTAGE",
                url="https://www.alphavantage.co",
            )

            result = {
                "symbol": symbol,
                "overview": overview_dict,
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
        # Base score from net flows (assume -10B to +10B range)
        base_score = max(0, min(100, (net_flows + 10) * 100 / 20))

        # Adjust for momentum
        momentum_adjustment = momentum * 10

        return max(0, min(100, base_score + momentum_adjustment))