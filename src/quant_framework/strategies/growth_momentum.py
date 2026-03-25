"""
Growth Momentum 策略 - 成长动量

成长因子 (50%) + 动量因子 (40%) + 质量因子 (10%)
"""

from typing import List

from core.strategy import Strategy, StrategyConfig
from factors.momentum import PriceMomentumFactor, VolumeRatioFactor, TurnoverFactor
from factors.quality import ROEFactor, GrowthFactor


class GrowthMomentumStrategy(Strategy):
    """
    成长动量策略

    因子权重:
    - 成长因子 (50%): 营收增长 + 利润增长
    - 动量因子 (40%): 20日涨幅 + 量比 + 换手率
    - 质量因子 (10%): ROE
    """

    def __init__(self, max_positions: int = 20):
        config = StrategyConfig(
            name="GrowthMomentum",
            description="成长动量策略",
            factor_weights={
                "Growth": 0.50,
                "Momentum_20D": 0.20,
                "VolumeRatio": 0.10,
                "Turnover": 0.10,
                "ROE": 0.10
            },
            max_positions=max_positions,
            rebalance_freq=10
        )
        super().__init__(config)

        # 注册因子
        self.register_factor(GrowthFactor(weight=0.50))
        self.register_factor(PriceMomentumFactor(period=20, weight=0.20))
        self.register_factor(VolumeRatioFactor(weight=0.10))
        self.register_factor(TurnoverFactor(weight=0.10))
        self.register_factor(ROEFactor(weight=0.10))

    def get_data_requirements(self) -> List[str]:
        """声明数据需求"""
        return [
            "open", "high", "low", "close", "volume",
            "revenue_growth", "profit_growth",
            "roe_ttm", "turnover"
        ]
