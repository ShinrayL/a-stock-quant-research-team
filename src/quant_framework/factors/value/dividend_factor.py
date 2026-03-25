"""
股息率因子

价值因子，股息率越高得分越高。
"""

import pandas as pd
from core.factor import Factor, FactorResult


class DividendFactor(Factor):
    """股息率因子"""

    def __init__(self, weight: float = 1.0, min_yield: float = 0, max_yield: float = 5):
        super().__init__(name="Dividend", weight=weight)
        self.min_yield = min_yield
        self.max_yield = max_yield

    def calculate(self, stock_data: pd.DataFrame, date: str, **kwargs) -> FactorResult:
        """计算股息率因子得分"""
        latest = stock_data[stock_data['date'] <= date].iloc[-1] if not stock_data.empty else None

        if latest is None:
            return FactorResult(score=50, raw_value=None, metadata={'error': 'No data'})

        div_yield = latest.get('dividend_yield') or latest.get('dv_ttm') or latest.get('DividendYield')

        if div_yield is None or pd.isna(div_yield):
            return FactorResult(score=50, raw_value=None, metadata={'error': 'Dividend yield not available'})

        div_yield = float(div_yield)

        # 计算得分（股息率越高越好）
        if div_yield >= self.max_yield:
            score = 100
        elif div_yield <= self.min_yield:
            score = 0
        else:
            score = (div_yield - self.min_yield) / (self.max_yield - self.min_yield) * 100

        return FactorResult(
            score=round(score, 2),
            raw_value=div_yield,
            metadata={'dividend_yield': div_yield, 'date': date}
        )
