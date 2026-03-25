"""
ROE 因子 - 净资产收益率

质量因子，ROE 越高表示公司盈利能力越强。
"""

import pandas as pd
from core.factor import Factor, FactorResult


class ROEFactor(Factor):
    """
    ROE 因子

    净资产收益率，衡量股东权益的收益水平。
    """

    def __init__(
        self,
        weight: float = 1.0,
        min_roe: float = 0,
        max_roe: float = 20
    ):
        super().__init__(name="ROE", weight=weight)
        self.min_roe = min_roe
        self.max_roe = max_roe

    def calculate(self, stock_data: pd.DataFrame, date: str, **kwargs) -> FactorResult:
        """计算 ROE 因子得分"""
        latest = stock_data[stock_data['date'] <= date].iloc[-1] if not stock_data.empty else None

        if latest is None:
            return FactorResult(score=50, raw_value=None, metadata={'error': 'No data'})

        roe = latest.get('roe_ttm') or latest.get('roe') or latest.get('ROE_TTM') or latest.get('ROE')

        if roe is None or pd.isna(roe):
            return FactorResult(score=50, raw_value=None, metadata={'error': 'ROE not available'})

        roe = float(roe)

        # 计算得分
        if roe >= self.max_roe:
            score = 100
        elif roe <= self.min_roe:
            score = 0
        else:
            score = (roe - self.min_roe) / (self.max_roe - self.min_roe) * 100

        return FactorResult(
            score=round(score, 2),
            raw_value=roe,
            metadata={'roe': roe, 'date': date}
        )
