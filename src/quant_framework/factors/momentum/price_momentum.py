"""
价格动量因子 - N日涨幅

动量因子，涨幅越高得分越高。
"""

import pandas as pd
from core.factor import Factor, FactorResult


class PriceMomentumFactor(Factor):
    """
    价格动量因子

    计算 N 日涨幅，涨幅越高得分越高。
    """

    def __init__(
        self,
        weight: float = 1.0,
        period: int = 20,
        min_change: float = -10,
        max_change: float = 30
    ):
        super().__init__(name=f"Momentum_{period}D", weight=weight)
        self.period = period
        self.min_change = min_change
        self.max_change = max_change

    def calculate(self, stock_data: pd.DataFrame, date: str, **kwargs) -> FactorResult:
        """计算动量因子得分"""
        if stock_data.empty or len(stock_data) < self.period:
            return FactorResult(score=50, raw_value=None, metadata={'error': 'Insufficient data'})

        # 获取日期前的数据
        data_before = stock_data[stock_data['date'] <= date]
        if len(data_before) < self.period:
            return FactorResult(score=50, raw_value=None, metadata={'error': 'Insufficient history'})

        # 计算 N 日涨幅
        current_price = data_before.iloc[-1].get('close')
        past_price = data_before.iloc[-self.period].get('close')

        if current_price is None or past_price is None or past_price == 0:
            return FactorResult(score=50, raw_value=None, metadata={'error': 'Price data unavailable'})

        change_pct = (current_price - past_price) / past_price * 100

        # 计算得分
        if change_pct >= self.max_change:
            score = 100
        elif change_pct <= self.min_change:
            score = 0
        else:
            score = (change_pct - self.min_change) / (self.max_change - self.min_change) * 100

        return FactorResult(
            score=round(score, 2),
            raw_value=change_pct,
            metadata={
                'change_pct': round(change_pct, 2),
                f'price_{self.period}d_ago': past_price,
                'current_price': current_price,
                'date': date
            }
        )
