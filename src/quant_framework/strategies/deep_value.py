"""
Deep Value 策略 - 深度价值

价值因子主导：低PE + 低PB + 高股息
"""

from typing import List

from core.strategy import Strategy, StrategyConfig
from factors.value import PEFactor, PBFactor, DividendFactor


class DeepValueStrategy(Strategy):
    """
    深度价值策略

    因子权重:
    - PE (35%): 市盈率，越低越好
    - PB (35%): 市净率，越低越好
    - Dividend (30%): 股息率，越高越好

    Example:
        strategy = DeepValueStrategy()
        selected = strategy.select_stocks(stocks_data, date="20240318")
    """

    def __init__(self, max_positions: int = 20):
        config = StrategyConfig(
            name="DeepValue",
            description="深度价值策略：低PE + 低PB + 高股息",
            factor_weights={
                "PE": 0.35,
                "PB": 0.35,
                "Dividend": 0.30
            },
            max_positions=max_positions,
            rebalance_freq=10
        )
        super().__init__(config)

        # 注册因子
        self.register_factor(PEFactor(weight=0.35))
        self.register_factor(PBFactor(weight=0.35))
        self.register_factor(DividendFactor(weight=0.30))

    def get_data_requirements(self) -> List[str]:
        """声明数据需求"""
        return [
            "open", "high", "low", "close", "volume",
            "pe_ttm", "pb_lf", "dividend_yield"
        ]
