"""
Factor 基类模块 - 原子能力抽象

每个 Factor 只负责计算一个指标得分，是策略的基本构建单元。
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, List, Optional, Any
from datetime import datetime
import pandas as pd


@dataclass
class FactorResult:
    """因子计算结果"""
    score: float  # 0-100 标准化得分
    raw_value: Any  # 原始值
    metadata: Dict[str, Any]  # 额外信息

    def __post_init__(self):
        # 确保得分在 0-100 范围内
        self.score = max(0, min(100, float(self.score)))


class Factor(ABC):
    """
    因子基类 - 原子能力抽象

    每个因子只计算一个指标得分，通过权重组合形成策略。

    Example:
        class PEFactor(Factor):
            def calculate(self, stock_data, date, **kwargs):
                pe = stock_data.get('pe_ttm')
                if pe is None or pe <= 0:
                    return FactorResult(score=50, raw_value=None, metadata={'error': 'Invalid PE'})

                # PE 越低得分越高
                score = max(0, min(100, (30 - pe) / 30 * 100))
                return FactorResult(score=score, raw_value=pe, metadata={'pe': pe})
    """

    def __init__(self, name: Optional[str] = None, weight: float = 1.0):
        """
        初始化因子

        Args:
            name: 因子名称，默认使用类名
            weight: 因子权重（在策略组合中使用）
        """
        self.name = name or self.__class__.__name__
        self.weight = weight
        self._cache: Dict[str, FactorResult] = {}

    @abstractmethod
    def calculate(
        self,
        stock_data: pd.DataFrame,
        date: str,
        **kwargs
    ) -> FactorResult:
        """
        计算因子得分

        Args:
            stock_data: 股票历史数据 DataFrame
            date: 计算日期 (YYYYMMDD)
            **kwargs: 额外参数

        Returns:
            FactorResult: 因子计算结果
        """
        pass

    def calculate_batch(
        self,
        stocks_data: Dict[str, pd.DataFrame],
        date: str,
        **kwargs
    ) -> Dict[str, FactorResult]:
        """
        批量计算多只股票因子得分

        Args:
            stocks_data: {code: DataFrame} 股票数据字典
            date: 计算日期

        Returns:
            Dict[str, FactorResult]: {code: FactorResult}
        """
        results = {}
        for code, data in stocks_data.items():
            try:
                cache_key = f"{code}_{date}"
                if cache_key in self._cache:
                    results[code] = self._cache[cache_key]
                else:
                    result = self.calculate(data, date, **kwargs)
                    self._cache[cache_key] = result
                    results[code] = result
            except Exception as e:
                results[code] = FactorResult(
                    score=50,
                    raw_value=None,
                    metadata={'error': str(e)}
                )
        return results

    def clear_cache(self):
        """清空缓存"""
        self._cache.clear()

    def __repr__(self):
        return f"{self.__class__.__name__}(name='{self.name}', weight={self.weight})"
