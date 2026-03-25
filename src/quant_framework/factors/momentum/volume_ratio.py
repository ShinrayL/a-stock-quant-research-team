"""
量比因子

动量因子，量比越高表示成交活跃度越高。
"""

import pandas as pd
from core.factor import Factor, FactorResult


class VolumeRatioFactor(Factor):
    """
    量比因子

    当前成交量 / 过去N日平均成交量
    """

    def __init__(
        self,
        weight: float = 1.0,
        period: int = 5,
        min_ratio: float = 0.5,
        max_ratio: float = 3.0
    ):
        super().__init__(name="VolumeRatio", weight=weight)
        self.period = period
        self.min_ratio = min_ratio
        self.max_ratio = max_ratio

    def calculate(self, stock_data: pd.DataFrame, date: str, **kwargs) -> FactorResult:
        """计算量比因子得分"""
        if stock_data.empty or len(stock_data) < self.period + 1:
            return FactorResult(score=50, raw_value=None, metadata={'error': 'Insufficient data'})

        data_before = stock_data[stock_data['date'] <= date]
        if len(data_before) < self.period + 1:
            return FactorResult(score=50, raw_value=None, metadata={'error': 'Insufficient history'})

        # 当前成交量
        current_volume = data_before.iloc[-1].get('volume')

        # 过去N日平均成交量（不含当日）
        past_volumes = data_before.iloc[-self.period-1:-1]['volume']
        avg_volume = past_volumes.mean()

        if current_volume is None or avg_volume is None or avg_volume == 0:
            return FactorResult(score=50, raw_value=None, metadata={'error': 'Volume data unavailable'})

        volume_ratio = current_volume / avg_volume

        # 计算得分
        if volume_ratio >= self.max_ratio:
            score = 100
        elif volume_ratio <= self.min_ratio:
            score = 0
        else:
            score = (volume_ratio - self.min_ratio) / (self.max_ratio - self.min_ratio) * 100

        return FactorResult(
            score=round(score, 2),
            raw_value=volume_ratio,
            metadata={
                'volume_ratio': round(volume_ratio, 2),
                'current_volume': current_volume,
                'avg_volume': round(avg_volume, 2),
                'date': date
            }
        )
