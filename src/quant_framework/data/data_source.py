"""
DataSource 基类模块 - 数据源抽象
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
import pandas as pd


class DataSource(ABC):
    """
    数据源基类

    所有数据源（本地文件、MCP、妙想）都继承此类。
    """

    def __init__(self, name: str):
        """
        初始化数据源

        Args:
            name: 数据源名称
        """
        self.name = name
        self._cache: Dict[str, pd.DataFrame] = {}

    @abstractmethod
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
        获取数据

        Args:
            codes: 股票代码列表
            fields: 字段列表
            start_date: 开始日期
            end_date: 结束日期
            frequency: 数据频率

        Returns:
            Dict[str, pd.DataFrame]: {code: DataFrame}
        """
        pass

    def is_available(self) -> bool:
        """
        检查数据源是否可用

        Returns:
            bool: 是否可用
        """
        return True

    def clear_cache(self):
        """清空缓存"""
        self._cache.clear()
