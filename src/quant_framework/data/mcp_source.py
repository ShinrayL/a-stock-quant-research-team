"""
MCPDataSource 模块 - MCP Stock SDK 数据源

通过 MCP 工具获取实时行情和历史数据。
"""

from typing import Dict, List, Optional
import pandas as pd

from .data_source import DataSource


class MCPDataSource(DataSource):
    """
    MCP Stock SDK 数据源

    通过 MCP 工具获取实时行情和历史数据。
    需要配置 MCP Stock SDK。

    Example:
        source = MCPDataSource()
        data = source.fetch(
            codes=["sh600519", "sz000858"],
            fields=["open", "high", "low", "close", "volume"],
            start_date="20240101",
            end_date="20241231"
        )
    """

    def __init__(self):
        super().__init__(name="mcp")
        self._mcp_available = None

    def is_available(self) -> bool:
        """检查 MCP 是否可用"""
        if self._mcp_available is None:
            try:
                # 尝试导入 MCP 工具
                from mcp__stock_sdk__get_a_share_quotes import (
                    mcp__stock_sdk__get_a_share_quotes
                )
                self._mcp_available = True
            except ImportError:
                self._mcp_available = False
        return self._mcp_available

    def fetch(
        self,
        codes: List[str],
        fields: List[str],
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        frequency: str = "daily",
        **kwargs
    ) -> Dict[str, pd.DataFrame]:
        """
        通过 MCP 获取数据

        Args:
            codes: 股票代码列表 (sh600519, sz000858)
            fields: 字段列表
            start_date: 开始日期
            end_date: 结束日期
            frequency: 数据频率

        Returns:
            Dict[str, pd.DataFrame]: {code: DataFrame}
        """
        if not self.is_available():
            raise RuntimeError("MCP Stock SDK 不可用")

        if frequency == "daily" and start_date and end_date:
            return self._fetch_history(codes, fields, start_date, end_date)
        else:
            return self._fetch_quotes(codes, fields)

    def _fetch_history(
        self,
        codes: List[str],
        fields: List[str],
        start_date: str,
        end_date: str
    ) -> Dict[str, pd.DataFrame]:
        """获取历史K线数据"""
        from mcp__stock_sdk__get_history_kline import (
            mcp__stock_sdk__get_history_kline
        )

        results = {}

        for code in codes:
            try:
                # 移除交易所前缀
                symbol = code.replace("sh", "").replace("sz", "")

                # 调用 MCP 工具
                data = mcp__stock_sdk__get_history_kline(
                    symbol=symbol,
                    start_date=start_date,
                    end_date=end_date,
                    period="daily"
                )

                if data and "data" in data:
                    df = pd.DataFrame(data["data"])
                    df["date"] = df["date"].astype(str)
                    results[code] = df
                else:
                    results[code] = pd.DataFrame()

            except Exception as e:
                print(f"获取 {code} 历史数据失败: {e}")
                results[code] = pd.DataFrame()

        return results

    def _fetch_quotes(
        self,
        codes: List[str],
        fields: List[str]
    ) -> Dict[str, pd.DataFrame]:
        """获取实时行情"""
        from mcp__stock_sdk__get_a_share_quotes import (
            mcp__stock_sdk__get_a_share_quotes
        )

        results = {}

        try:
            data = mcp__stock_sdk__get_a_share_quotes(codes=codes)

            if data and "data" in data:
                for item in data["data"]:
                    code = item.get("code", "")
                    df = pd.DataFrame([item])
                    results[code] = df

        except Exception as e:
            print(f"获取实时行情失败: {e}")

        # 为缺失的股票返回空DataFrame
        for code in codes:
            if code not in results:
                results[code] = pd.DataFrame()

        return results
