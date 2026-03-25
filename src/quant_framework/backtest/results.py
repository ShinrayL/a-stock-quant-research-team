"""
BacktestResults - 回测结果类
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
import json


@dataclass
class BacktestResults:
    """
    回测结果

    Attributes:
        strategy_name: 策略名称
        start_date: 开始日期
        end_date: 结束日期
        initial_capital: 初始资金
        final_value: 最终资产
        total_return: 总收益率
        annualized_return: 年化收益
        max_drawdown: 最大回撤
        sharpe_ratio: 夏普比率
        trades: 交易记录
        weekly_returns: 周收益序列
    """

    strategy_name: str
    start_date: str
    end_date: str
    initial_capital: float
    final_value: float
    total_return: float
    annualized_return: float
    max_drawdown: float
    sharpe_ratio: float
    volatility: float
    total_trades: int
    trades: List[Dict]
    weekly_returns: List[Dict]
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'strategy_name': self.strategy_name,
            'start_date': self.start_date,
            'end_date': self.end_date,
            'initial_capital': self.initial_capital,
            'final_value': self.final_value,
            'total_return': self.total_return,
            'annualized_return': self.annualized_return,
            'max_drawdown': self.max_drawdown,
            'sharpe_ratio': self.sharpe_ratio,
            'volatility': self.volatility,
            'total_trades': self.total_trades,
            'trades': self.trades,
            'weekly_returns': self.weekly_returns,
            'metadata': self.metadata
        }

    def to_json(self, filepath: str):
        """保存为 JSON"""
        with open(filepath, 'w') as f:
            json.dump(self.to_dict(), f, indent=2, default=str)

    def print_summary(self):
        """打印结果摘要"""
        print("\n" + "=" * 60)
        print(f"回测结果: {self.strategy_name}")
        print("=" * 60)
        print(f"回测周期: {self.start_date} ~ {self.end_date}")
        print(f"初始资金: {self.initial_capital:,.0f}")
        print(f"最终资产: {self.final_value:,.0f}")
        print(f"总收益率: {self.total_return:.2%}")
        print(f"年化收益: {self.annualized_return:.2%}")
        print(f"最大回撤: {self.max_drawdown:.2%}")
        print(f"夏普比率: {self.sharpe_ratio:.2f}")
        print(f"年化波动: {self.volatility:.2%}")
        print(f"总交易数: {self.total_trades}")
        print("=" * 60)

    @classmethod
    def from_dict(cls, data: Dict) -> 'BacktestResults':
        """从字典创建"""
        return cls(
            strategy_name=data.get('strategy_name', 'Unknown'),
            start_date=data.get('start_date', ''),
            end_date=data.get('end_date', ''),
            initial_capital=data.get('initial_capital', 0),
            final_value=data.get('final_value', 0),
            total_return=data.get('total_return', 0),
            annualized_return=data.get('annualized_return', 0),
            max_drawdown=data.get('max_drawdown', 0),
            sharpe_ratio=data.get('sharpe_ratio', 0),
            volatility=data.get('volatility', 0),
            total_trades=data.get('total_trades', 0),
            trades=data.get('trades', []),
            weekly_returns=data.get('weekly_returns', []),
            metadata=data.get('metadata', {})
        )
