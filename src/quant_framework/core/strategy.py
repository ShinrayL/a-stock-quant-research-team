"""
Strategy 基类模块 - 策略组合抽象

策略是多个 Factor 的加权组合，支持声明式配置。
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Type
from datetime import datetime
import pandas as pd

from .factor import Factor, FactorResult


@dataclass
class StrategyConfig:
    """策略配置"""
    name: str
    description: str = ""
    factor_weights: Dict[str, float] = field(default_factory=dict)
    max_positions: int = 20
    min_score: float = 0.0
    rebalance_freq: int = 10  # 调仓频率（交易日）

    def __post_init__(self):
        # 归一化权重
        total = sum(self.factor_weights.values())
        if total > 0 and total != 1.0:
            self.factor_weights = {
                k: v / total for k, v in self.factor_weights.items()
            }


@dataclass
class StockScore:
    """股票评分结果"""
    code: str
    total_score: float
    factor_scores: Dict[str, FactorResult]
    rank: int = 0


class Strategy(ABC):
    """
    策略基类 - 因子组合抽象

    策略通过组合多个 Factor 形成完整的投资逻辑。
    支持声明式配置和程序化配置两种方式。

    Example:
        # 声明式配置
        config = StrategyConfig(
            name="DeepValue",
            factor_weights={
                "PEFactor": 0.35,
                "PBFactor": 0.35,
                "DividendFactor": 0.30
            }
        )

        # 程序化配置
        strategy = Strategy.from_config(config)
        strategy.register_factor(PEFactor(weight=0.35))
        strategy.register_factor(PBFactor(weight=0.35))
    """

    def __init__(self, config: Optional[StrategyConfig] = None):
        """
        初始化策略

        Args:
            config: 策略配置，None 时使用默认配置
        """
        self.config = config or StrategyConfig(name=self.__class__.__name__)
        self._factors: Dict[str, Factor] = {}
        self._factor_registry: Dict[str, Type[Factor]] = {}

    def register_factor(self, factor: Factor) -> 'Strategy':
        """
        注册因子

        Args:
            factor: 因子实例

        Returns:
            self: 支持链式调用
        """
        self._factors[factor.name] = factor
        return self

    def register_factor_class(self, name: str, factor_class: Type[Factor]):
        """
        注册因子类（用于声明式实例化）

        Args:
            name: 因子名称
            factor_class: 因子类
        """
        self._factor_registry[name] = factor_class

    def build_from_config(self) -> 'Strategy':
        """
        根据配置构建因子组合

        Returns:
            self: 支持链式调用
        """
        for factor_name, weight in self.config.factor_weights.items():
            if factor_name in self._factor_registry:
                factor_class = self._factor_registry[factor_name]
                factor = factor_class(weight=weight)
                self.register_factor(factor)
        return self

    def calculate_scores(
        self,
        stocks_data: Dict[str, pd.DataFrame],
        date: str,
        **kwargs
    ) -> List[StockScore]:
        """
        计算所有股票的综合得分

        Args:
            stocks_data: {code: DataFrame} 股票数据字典
            date: 计算日期

        Returns:
            List[StockScore]: 按总分排序的股票评分列表
        """
        scores = []

        for code, data in stocks_data.items():
            factor_scores = {}
            total_score = 0.0
            total_weight = 0.0

            for factor in self._factors.values():
                try:
                    result = factor.calculate(data, date, **kwargs)
                    factor_scores[factor.name] = result
                    total_score += result.score * factor.weight
                    total_weight += factor.weight
                except Exception as e:
                    factor_scores[factor.name] = FactorResult(
                        score=50, raw_value=None, metadata={'error': str(e)}
                    )
                    total_weight += factor.weight

            # 归一化总分
            if total_weight > 0:
                total_score = total_score / total_weight

            scores.append(StockScore(
                code=code,
                total_score=round(total_score, 2),
                factor_scores=factor_scores
            ))

        # 排序并添加排名
        scores.sort(key=lambda x: x.total_score, reverse=True)
        for i, score in enumerate(scores):
            score.rank = i + 1

        return scores

    def select_stocks(
        self,
        stocks_data: Dict[str, pd.DataFrame],
        date: str,
        top_n: Optional[int] = None,
        **kwargs
    ) -> List[StockScore]:
        """
        选股 - 返回 TOP N 股票

        Args:
            stocks_data: {code: DataFrame} 股票数据字典
            date: 计算日期
            top_n: 选股数量，默认使用 config.max_positions

        Returns:
            List[StockScore]: TOP N 股票列表
        """
        top_n = top_n or self.config.max_positions
        scores = self.calculate_scores(stocks_data, date, **kwargs)

        # 过滤最低分数
        scores = [s for s in scores if s.total_score >= self.config.min_score]

        return scores[:top_n]

    def get_target_portfolio(
        self,
        selected_stocks: List[StockScore]
    ) -> Dict[str, float]:
        """
        获取目标组合权重（默认等权）

        Args:
            selected_stocks: 选中的股票列表

        Returns:
            Dict[str, float]: {code: target_weight}
        """
        if not selected_stocks:
            return {}

        weight = 1.0 / len(selected_stocks)
        return {s.code: weight for s in selected_stocks}

    @abstractmethod
    def get_data_requirements(self) -> List[str]:
        """
        声明数据需求

        Returns:
            List[str]: 所需数据字段列表
        """
        pass

    def __repr__(self):
        return f"{self.__class__.__name__}(config={self.config.name}, factors={list(self._factors.keys())})"
