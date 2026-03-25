"""
PB 因子 - 市净率

估值因子，PB 越低得分越高。
"""

import pandas as pd
from core.factor import Factor, FactorResult


class PBFactor(Factor):
    """市净率因子"""

    def __init__(self, weight: float = 1.0, min_pb: float = 0, max_pb: float = 3):
        super().__init__(name="PB", weight=weight)
        self.min_pb = min_pb
        self.max_pb = max_pb

    def calculate(self, stock_data: pd.DataFrame, date: str, **kwargs) -> FactorResult:
        """计算 PB 因子得分"""
        latest = stock_data[stock_data['date'] <= date].iloc[-1] if not stock_data.empty else None

        if latest is None:
            return FactorResult(score=50, raw_value=None, metadata={'error': 'No data'})

        pb = latest.get('pb_lf') or latest.get('pb') or latest.get('PB_LF') or latest.get('PB')

        if pb is None or pd.isna(pb):
            return FactorResult(score=50, raw_value=None, metadata={'error': 'PB not available'})

        pb = float(pb)

        # 计算得分
        if pb <= 0:
            score = 0
        elif pb < self.min_pb:
            score = 100
        elif pb > self.max_pb:
            score = 0
        else:
            score = (self.max_pb - pb) / (self.max_pb - self.min_pb) * 100

        return FactorResult(
            score=round(score, 2),
            raw_value=pb,
            metadata={'pb': pb, 'date': date}
        )
