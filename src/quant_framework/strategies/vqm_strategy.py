"""
VQM 策略 - Value Quality Momentum 均衡配置

价值 (35%) + 质量 (35%) + 动量 (20%) + 资金 (10%)
"""

from typing import List

from core.strategy import Strategy, StrategyConfig
from factors.value import PEFactor, PBFactor
from factors.quality import ROEFactor, GrowthFactor
from factors.momentum import PriceMomentumFactor, VolumeRatioFactor


class VQMStrategy(Strategy):
    """
    VQM 均衡配置策略

    因子权重:
    - 价值因子 (35%): PE + PB
    - 质量因子 (35%): ROE + Growth
    - 动量因子 (20%): 20日涨幅
    - 资金因子 (10%): 量比
    """

    def __init__(self, max_positions: int = 20):
        config = StrategyConfig(
            name="VQM",
            description="价值质量动量均衡策略",
            factor_weights={
                "PE": 0.175,
                "PB": 0.175,
                "ROE": 0.20,
                "Growth": 0.15,
                "Momentum_20D": 0.20,
                "VolumeRatio": 0.10
            },
            max_positions=max_positions,
            rebalance_freq=10
        )
        super().__init__(config)

        # 注册因子
        self.register_factor(PEFactor(weight=0.175))
        self.register_factor(PBFactor(weight=0.175))
        self.register_factor(ROEFactor(weight=0.20))
        self.register_factor(GrowthFactor(weight=0.15))
        self.register_factor(PriceMomentumFactor(period=20, weight=0.20))
        self.register_factor(VolumeRatioFactor(weight=0.10))

    def get_data_requirements(self) -> List[str]:
        """声明数据需求"""
        return [
            "open", "high", "low", "close", "volume",
            "pe_ttm", "pb_lf",
            "roe_ttm", "revenue_growth", "profit_growth"
        ]
