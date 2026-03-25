"""
成长性因子

质量因子，营收和利润增长率越高越好。
"""

import pandas as pd
from core.factor import Factor, FactorResult


class GrowthFactor(Factor):
    """
    成长性因子

    综合营收增长率和净利润增长率。
    """

    def __init__(
        self,
        weight: float = 1.0,
        min_growth: float = -10,
        max_growth: float = 30
    ):
        super().__init__(name="Growth", weight=weight)
        self.min_growth = min_growth
        self.max_growth = max_growth

    def calculate(self, stock_data: pd.DataFrame, date: str, **kwargs) -> FactorResult:
        """计算成长性因子得分"""
        latest = stock_data[stock_data['date'] <= date].iloc[-1] if not stock_data.empty else None

        if latest is None:
            return FactorResult(score=50, raw_value=None, metadata={'error': 'No data'})

        # 获取营收增长
        revenue_growth = latest.get('revenue_growth') or latest.get(' RevenueGrowth')
        # 获取利润增长
        profit_growth = latest.get('profit_growth') or latest.get('ProfitGrowth')

        # 计算综合增长得分
        scores = []
        metadata = {}

        if revenue_growth is not None and not pd.isna(revenue_growth):
            revenue_growth = float(revenue_growth)
            if revenue_growth >= self.max_growth:
                rev_score = 100
            elif revenue_growth <= self.min_growth:
                rev_score = 0
            else:
                rev_score = (revenue_growth - self.min_growth) / (self.max_growth - self.min_growth) * 100
            scores.append(rev_score)
            metadata['revenue_growth'] = revenue_growth

        if profit_growth is not None and not pd.isna(profit_growth):
            profit_growth = float(profit_growth)
            if profit_growth >= self.max_growth:
                profit_score = 100
            elif profit_growth <= self.min_growth:
                profit_score = 0
            else:
                profit_score = (profit_growth - self.min_growth) / (self.max_growth - self.min_growth) * 100
            scores.append(profit_score)
            metadata['profit_growth'] = profit_growth

        if not scores:
            return FactorResult(score=50, raw_value=None, metadata={'error': 'Growth data unavailable'})

        # 综合得分
        avg_score = sum(scores) / len(scores)
        metadata['date'] = date

        return FactorResult(
            score=round(avg_score, 2),
            raw_value=metadata.get('revenue_growth') or metadata.get('profit_growth'),
            metadata=metadata
        )
