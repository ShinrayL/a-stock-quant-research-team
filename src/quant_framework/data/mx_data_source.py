"""
MXDataSource 模块 - 妙想金融数据源

通过 mx_data Skill 获取东方财富权威金融数据。
支持行情、财务指标、资金流向、估值等多类数据查询。
"""

import os
import json
import urllib.request
from typing import Dict, List, Optional, Any
import pandas as pd

from .data_source import DataSource


DEFAULT_APIKEY = ""  # 请通过环境变量 MX_APIKEY 设置或使用自己的 API Key
API_URL = "https://mkapi2.dfcfs.com/finskillshub/api/claw/query"


class MXDataSource(DataSource):
    """
    妙想金融数据源

    通过 mx_data Skill 获取东方财富权威金融数据。
    支持通过自然语言查询行情、财务、资金流向等数据。

    Example:
        source = MXDataSource()

        # 查询个股最新价
        data = source.fetch_quotes(["贵州茅台", "东方财富"])

        # 查询财务指标
        data = source.fetch_financial_metrics(
            names=["贵州茅台", "比亚迪"],
            metrics=["净利润", "ROE", "市盈率"]
        )

        # 查询资金流向
        data = source.fetch_fund_flow(["宁德时代", "五粮液"])
    """

    # 常用指标映射表（中文名 -> 查询用语）
    METRIC_MAP = {
        # 行情指标
        "最新价": "最新价",
        "收盘价": "收盘价",
        "开盘价": "开盘价",
        "最高价": "最高价",
        "最低价": "最低价",
        "涨跌幅": "涨跌幅",
        "成交量": "成交量",
        "成交额": "成交额",
        "换手率": "换手率",

        # 估值指标
        "pe": "市盈率",
        "市盈率": "市盈率",
        "pb": "市净率",
        "市净率": "市净率",
        "市值": "总市值",
        "总市值": "总市值",
        "流通市值": "流通市值",

        # 财务指标
        "净利润": "净利润",
        "营收": "营业收入",
        "营业收入": "营业收入",
        "roe": "ROE",
        "ROE": "ROE",
        "资产负债率": "资产负债率",
        "毛利率": "毛利率",
        "净利率": "净利率",

        # 资金流向
        "主力净流入": "主力资金流向",
        "主力资金流向": "主力资金流向",
        "散户净流入": "散户资金流向",
        "散户资金流向": "散户资金流向",
    }

    def __init__(self, apikey: Optional[str] = None):
        """
        初始化妙想数据源

        Args:
            apikey: API密钥，默认从环境变量 MX_APIKEY 获取
        """
        super().__init__(name="mx_data")
        self.apikey = apikey or os.environ.get("MX_APIKEY") or DEFAULT_APIKEY

    def is_available(self) -> bool:
        """检查数据源是否可用"""
        return bool(self.apikey)

    def _query(self, query_text: str) -> Dict[str, Any]:
        """
        执行妙想数据查询

        Args:
            query_text: 自然语言查询语句

        Returns:
            API返回的JSON数据
        """
        headers = {
            "Content-Type": "application/json",
            "apikey": self.apikey
        }

        data = {"toolQuery": query_text}

        req = urllib.request.Request(
            API_URL,
            data=json.dumps(data).encode("utf-8"),
            headers=headers,
            method="POST"
        )

        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                return json.loads(response.read().decode("utf-8"))
        except Exception as e:
            print(f"查询失败: {e}")
            return {"data": {}}

    def _parse_table_data(self, item: Dict[str, Any]) -> pd.DataFrame:
        """
        解析表格数据为DataFrame

        Args:
            item: dataTableDTOList中的单个数据项

        Returns:
            DataFrame
        """
        table = item.get("table", {})
        name_map = item.get("nameMap", {})

        if not table:
            return pd.DataFrame()

        # 构建DataFrame
        data = {}

        # headName 是时间/维度列
        if "headName" in table:
            data["时间"] = table["headName"]

        # 添加指标列
        for key, values in table.items():
            if key == "headName":
                continue
            col_name = name_map.get(key, key)
            data[col_name] = values

        return pd.DataFrame(data)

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
        获取数据（DataRouter 兼容接口）

        Args:
            codes: 股票代码或名称列表
            fields: 字段列表
            start_date: 开始日期（非必须）
            end_date: 结束日期（非必须）
            frequency: 数据频率

        Returns:
            Dict[str, pd.DataFrame]: {code: DataFrame}
        """
        results = {}

        # 将字段转换为中文查询用语
        query_fields = []
        for f in fields:
            if f in self.METRIC_MAP:
                query_fields.append(self.METRIC_MAP[f])
            else:
                query_fields.append(f)

        field_text = "、".join(query_fields) if query_fields else "最新价"

        for code in codes:
            try:
                # 构建查询语句
                query_text = f"{code}{field_text}"

                result = self._query(query_text)
                data_tables = result.get("data", {}).get("dataTableDTOList", [])

                if data_tables:
                    df = self._parse_table_data(data_tables[0])
                    results[code] = df
                else:
                    results[code] = pd.DataFrame()

            except Exception as e:
                print(f"获取 {code} 数据失败: {e}")
                results[code] = pd.DataFrame()

        return results

    def fetch_quotes(self, names: List[str]) -> Dict[str, pd.DataFrame]:
        """
        查询股票最新行情

        Args:
            names: 股票名称列表，如 ["贵州茅台", "东方财富"]

        Returns:
            Dict[str, pd.DataFrame]: {name: DataFrame}
        """
        results = {}

        for name in names:
            result = self._query(f"{name}最新价、涨跌幅、成交量、市盈率、市净率")
            data_tables = result.get("data", {}).get("dataTableDTOList", [])

            if data_tables:
                df = self._parse_table_data(data_tables[0])
                results[name] = df
            else:
                results[name] = pd.DataFrame()

        return results

    def fetch_financial_metrics(
        self,
        names: List[str],
        metrics: List[str],
        year: Optional[str] = None
    ) -> Dict[str, pd.DataFrame]:
        """
        查询财务指标

        Args:
            names: 股票名称列表
            metrics: 指标列表，如 ["净利润", "ROE", "资产负债率"]
            year: 年度，如 "2023"，不填则查询最新

        Returns:
            Dict[str, pd.DataFrame]: {name: DataFrame}
        """
        results = {}
        metric_text = "、".join(metrics)

        for name in names:
            if year:
                query_text = f"{name}{year}年{metric_text}"
            else:
                query_text = f"{name}{metric_text}"

            result = self._query(query_text)
            data_tables = result.get("data", {}).get("dataTableDTOList", [])

            if data_tables:
                df = self._parse_table_data(data_tables[0])
                results[name] = df
            else:
                results[name] = pd.DataFrame()

        return results

    def fetch_fund_flow(self, names: List[str]) -> Dict[str, pd.DataFrame]:
        """
        查询资金流向

        Args:
            names: 股票名称列表

        Returns:
            Dict[str, pd.DataFrame]: {name: DataFrame}
        """
        results = {}

        for name in names:
            result = self._query(f"{name}主力资金流向")
            data_tables = result.get("data", {}).get("dataTableDTOList", [])

            if data_tables:
                df = self._parse_table_data(data_tables[0])
                results[name] = df
            else:
                results[name] = pd.DataFrame()

        return results

    def fetch_valuation(self, names: List[str]) -> Dict[str, pd.DataFrame]:
        """
        查询估值指标

        Args:
            names: 股票名称列表

        Returns:
            Dict[str, pd.DataFrame]: {name: DataFrame}
        """
        results = {}

        for name in names:
            result = self._query(f"{name}市盈率、市净率、总市值、流通市值")
            data_tables = result.get("data", {}).get("dataTableDTOList", [])

            if data_tables:
                df = self._parse_table_data(data_tables[0])
                results[name] = df
            else:
                results[name] = pd.DataFrame()

        return results

    def natural_query(self, query_text: str) -> Dict[str, Any]:
        """
        自然语言查询（原始接口）

        Args:
            query_text: 自然语言查询语句

        Returns:
            完整API响应数据
        """
        return self._query(query_text)
