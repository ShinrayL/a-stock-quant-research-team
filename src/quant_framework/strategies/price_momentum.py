"""
Price Momentum Strategy - 纯价格动量策略

只使用价格数据（OHLCV），不依赖估值/财务因子
适合测试新框架，无需额外财务数据

因子组合:
- 20日涨幅 (40%)
- 10日涨幅 (30%)
- 5日涨幅 (20%)
- 成交量趋势 (10%)
"""

from typing import List

from core.strategy import Strategy, StrategyConfig
from factors.momentum import PriceMomentumFactor, VolumeRatioFactor


class PriceMomentumStrategy(Strategy):
    """
    纯价格动量策略

    只使用 OHLCV 价格数据，无需估值/财务因子
    适合测试框架或价格驱动型交易

    因子权重:
    - Momentum_20D (40%): 20日涨幅
    - Momentum_10D (30%): 10日涨幅
    - Momentum_5D (20%): 5日涨幅
    - VolumeRatio (10%): 量比
    """

    def __init__(self, max_positions: int = 20):
        config = StrategyConfig(
            name="PriceMomentum",
            description="纯价格动量策略：只用OHLCV数据",
            factor_weights={
                "Momentum_20D": 0.40,
                "Momentum_10D": 0.30,
                "Momentum_5D": 0.20,
                "VolumeRatio": 0.10
            },
            max_positions=max_positions,
            rebalance_freq=10
        )
        super().__init__(config)

        # 注册因子（只使用价格数据）
        self.register_factor(PriceMomentumFactor(period=20, weight=0.40))
        self.register_factor(PriceMomentumFactor(period=10, weight=0.30))
        self.register_factor(PriceMomentumFactor(period=5, weight=0.20))
        self.register_factor(VolumeRatioFactor(weight=0.10))

    def get_data_requirements(self) -> List[str]:
        """声明数据需求 - 只需要OHLCV"""
        return ["date", "open", "high", "low", "close", "volume", "amount"]
