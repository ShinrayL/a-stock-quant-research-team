"""
PE 因子 - 市盈率

估值因子，PE 越低得分越高。
"""

import pandas as pd
from core.factor import Factor, FactorResult


class PEFactor(Factor):
    """
    市盈率因子

    评分逻辑：
    - PE < 0: 0分（亏损）
    - 0 < PE < 10: 100分
    - 10 < PE < 30: 线性递减
    - PE > 30: 0分

    Example:
        factor = PEFactor(weight=0.35)
        result = factor.calculate(stock_data, date="20240318")
    """

    def __init__(self, weight: float = 1.0, min_pe: float = 0, max_pe: float = 30):
        super().__init__(name="PE", weight=weight)
        self.min_pe = min_pe
        self.max_pe = max_pe

    def calculate(self, stock_data: pd.DataFrame, date: str, **kwargs) -> FactorResult:
        """计算 PE 因子得分"""
        # 获取最新数据
        latest = stock_data[stock_data['date'] <= date].iloc[-1] if not stock_data.empty else None

        if latest is None:
            return FactorResult(score=50, raw_value=None, metadata={'error': 'No data'})

        pe = latest.get('pe_ttm') or latest.get('pe') or latest.get('PE_TTM') or latest.get('PE')

        if pe is None or pd.isna(pe):
            return FactorResult(score=50, raw_value=None, metadata={'error': 'PE not available'})

        pe = float(pe)

        # 计算得分
        if pe <= 0:
            score = 0
        elif pe < self.min_pe:
            score = 100
        elif pe > self.max_pe:
            score = 0
        else:
            score = (self.max_pe - pe) / (self.max_pe - self.min_pe) * 100

        return FactorResult(
            score=round(score, 2),
            raw_value=pe,
            metadata={'pe': pe, 'date': date}
        )
