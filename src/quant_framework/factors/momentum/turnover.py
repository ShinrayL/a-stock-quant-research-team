"""
换手率因子

动量因子，换手率越高表示交易越活跃。
"""

import pandas as pd
from core.factor import Factor, FactorResult


class TurnoverFactor(Factor):
    """
    换手率因子

    当日换手率，表示交易活跃度。
    """

    def __init__(
        self,
        weight: float = 1.0,
        min_turnover: float = 0,
        max_turnover: float = 10
    ):
        super().__init__(name="Turnover", weight=weight)
        self.min_turnover = min_turnover
        self.max_turnover = max_turnover

    def calculate(self, stock_data: pd.DataFrame, date: str, **kwargs) -> FactorResult:
        """计算换手率因子得分"""
        latest = stock_data[stock_data['date'] <= date].iloc[-1] if not stock_data.empty else None

        if latest is None:
            return FactorResult(score=50, raw_value=None, metadata={'error': 'No data'})

        turnover = latest.get('turnover') or latest.get('hs') or latest.get('TURNOVER')

        if turnover is None or pd.isna(turnover):
            return FactorResult(score=50, raw_value=None, metadata={'error': 'Turnover not available'})

        turnover = float(turnover)

        # 计算得分
        if turnover >= self.max_turnover:
            score = 100
        elif turnover <= self.min_turnover:
            score = 0
        else:
            score = (turnover - self.min_turnover) / (self.max_turnover - self.min_turnover) * 100

        return FactorResult(
            score=round(score, 2),
            raw_value=turnover,
            metadata={'turnover': turnover, 'date': date}
        )
