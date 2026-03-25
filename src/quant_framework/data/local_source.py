"""
LocalDataSource 模块 - 本地文件数据源

从本地 JSON/CSV 文件加载历史数据。
"""

import os
import json
from typing import Dict, List, Optional
from datetime import datetime
import pandas as pd

from .data_source import DataSource


class LocalDataSource(DataSource):
    """
    本地文件数据源

    从 historical_data/ 目录加载 JSON 格式的股票数据。

    Example:
        source = LocalDataSource(data_dir="/path/to/historical_data")
        data = source.fetch(
            codes=["600519.SH", "000858.SZ"],
            fields=["open", "high", "low", "close", "volume"],
            start_date="20240101",
            end_date="20241231"
        )
    """

    def __init__(self, data_dir: str):
        """
        初始化本地数据源

        Args:
            data_dir: 数据目录路径
        """
        super().__init__(name="local")
        self.data_dir = data_dir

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
        从本地文件加载数据

        Args:
            codes: 股票代码列表
            fields: 字段列表
            start_date: 开始日期 (YYYYMMDD)
            end_date: 结束日期 (YYYYMMDD)
            frequency: 数据频率

        Returns:
            Dict[str, pd.DataFrame]: {code: DataFrame}
        """
        results = {}

        for code in codes:
            try:
                # 尝试加载本地文件
                df = self._load_stock_data(code)

                if df is not None and not df.empty:
                    # 过滤日期
                    if 'date' in df.columns:
                        if start_date:
                            df = df[df['date'] >= start_date]
                        if end_date:
                            df = df[df['date'] <= end_date]

                    # 过滤字段
                    available_fields = [f for f in fields if f in df.columns]
                    if available_fields:
                        df = df[available_fields + ['date'] if 'date' in df.columns else []]

                    # 重置索引确保唯一
                    df = df.reset_index(drop=True)

                    results[code] = df
                else:
                    results[code] = pd.DataFrame()

            except Exception as e:
                print(f"加载 {code} 数据失败: {e}")
                results[code] = pd.DataFrame()

        return results

    def _load_stock_data(self, code: str) -> Optional[pd.DataFrame]:
        """加载单只股票数据"""
        # 标准化代码
        code_clean = code.replace('.SH', '').replace('.SZ', '').replace('.BJ', '')

        # 尝试多个文件路径
        possible_paths = [
            os.path.join(self.data_dir, f"{code_clean}.json"),
            os.path.join(self.data_dir, f"{code}.json"),
        ]

        for path in possible_paths:
            if os.path.exists(path):
                with open(path, 'r') as f:
                    data = json.load(f)

                if isinstance(data, list):
                    df = pd.DataFrame(data)
                    # 去重：按日期去重，保留最后一条
                    if 'date' in df.columns:
                        df = df.drop_duplicates(subset=['date'], keep='last')
                    return df
                elif isinstance(data, dict) and 'data' in data:
                    df = pd.DataFrame(data['data'])
                    # 去重：按日期去重，保留最后一条
                    if 'date' in df.columns:
                        df = df.drop_duplicates(subset=['date'], keep='last')
                    return df

        return None

    def list_available_stocks(self) -> List[str]:
        """列出可用的股票代码"""
        stocks = []

        if os.path.exists(self.data_dir):
            for file in os.listdir(self.data_dir):
                if file.endswith('.json'):
                    code = file.replace('.json', '')
                    stocks.append(code)

        return stocks
