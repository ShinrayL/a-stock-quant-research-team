"""Core 模块 - 核心抽象类"""

from .factor import Factor, FactorResult
from .strategy import Strategy, StrategyConfig, StockScore
from .data_router import DataRouter, DataRequirement, DataPriority
from .execution import (
    ExecutionEngine,
    ExecutionContext,
    ExecutionMode,
    Signal,
    SignalType,
    Position
)

__all__ = [
    'Factor',
    'FactorResult',
    'Strategy',
    'StrategyConfig',
    'StockScore',
    'DataRouter',
    'DataRequirement',
    'DataPriority',
    'ExecutionEngine',
    'ExecutionContext',
    'ExecutionMode',
    'Signal',
    'SignalType',
    'Position',
]
