"""
Quant Framework - 模块化量化投资框架

支持多策略、多数据源、混合频率执行的量化回测和实盘框架。
"""

__version__ = "2.0.0"
__author__ = "A股量化投资研究团队"

# 核心抽象类
from .core.factor import Factor, FactorResult
from .core.strategy import Strategy, StrategyConfig
from .core.data_router import DataRouter, DataRequirement
from .core.execution import ExecutionEngine, ExecutionContext

# 数据层
from .data.data_source import DataSource
from .data.local_source import LocalDataSource
from .data.mcp_source import MCPDataSource

# 工具函数
from .utils.helpers import normalize_code, validate_date_range, calculate_returns

__all__ = [
    # Core
    'Factor',
    'FactorResult',
    'Strategy',
    'StrategyConfig',
    'DataRouter',
    'DataRequirement',
    'ExecutionEngine',
    'ExecutionContext',
    # Data
    'DataSource',
    'LocalDataSource',
    'MCPDataSource',
    # Utils
    'normalize_code',
    'validate_date_range',
    'calculate_returns',
]
