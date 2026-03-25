"""Factors 模块 - 核心因子库"""

# 价值因子
from .value.pe_factor import PEFactor
from .value.pb_factor import PBFactor
from .value.dividend_factor import DividendFactor

# 动量因子
from .momentum.price_momentum import PriceMomentumFactor
from .momentum.volume_ratio import VolumeRatioFactor
from .momentum.turnover import TurnoverFactor

# 质量因子
from .quality.roe_factor import ROEFactor
from .quality.growth_factor import GrowthFactor

__all__ = [
    # Value
    'PEFactor',
    'PBFactor',
    'DividendFactor',
    # Momentum
    'PriceMomentumFactor',
    'VolumeRatioFactor',
    'TurnoverFactor',
    # Quality
    'ROEFactor',
    'GrowthFactor',
]
