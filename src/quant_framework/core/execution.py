"""
Execution 模块 - 执行引擎抽象

支持不同频率（日频/双周）和不同模式（回测/模拟/实盘）的执行。
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime
from enum import Enum
import pandas as pd


class ExecutionMode(Enum):
    """执行模式"""
    BACKTEST = "backtest"      # 回测模式
    PAPER = "paper"            # 模拟盘
    LIVE = "live"              # 实盘


class SignalType(Enum):
    """信号类型"""
    BUY = "buy"
    SELL = "sell"
    HOLD = "hold"
    REBALANCE = "rebalance"
    STOP_LOSS = "stop_loss"
    STOP_GAIN = "stop_gain"


@dataclass
class Signal:
    """交易信号"""
    date: str
    code: str
    signal_type: SignalType
    target_weight: float = 0.0
    current_weight: float = 0.0
    price: float = 0.0
    reason: str = ""
    priority: int = 0          # 优先级，数字越小优先级越高


@dataclass
class Position:
    """持仓记录"""
    code: str
    entry_price: float
    entry_date: str
    shares: int = 0
    current_price: float = 0.0
    current_weight: float = 0.0


@dataclass
class ExecutionContext:
    """执行上下文"""
    date: str
    cash: float
    positions: Dict[str, Position]
    portfolio_value: float
    signals: List[Signal] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class ExecutionEngine(ABC):
    """
    执行引擎基类

    支持不同频率和不同模式的执行逻辑。

    Example:
        class BiWeeklyExecution(ExecutionEngine):
            def should_trade(self, date, context):
                # 每10个交易日调仓
                return self._is_rebalance_day(date)

            def generate_signals(self, date, context, strategy, data):
                # 选股并生成调仓信号
                selected = strategy.select_stocks(data, date)
                return self._create_rebalance_signals(selected, context)
    """

    def __init__(
        self,
        mode: ExecutionMode = ExecutionMode.BACKTEST,
        commission_rate: float = 0.001,
        slippage: float = 0.001,
        initial_capital: float = 1_000_000.0
    ):
        """
        初始化执行引擎

        Args:
            mode: 执行模式
            commission_rate: 佣金费率
            slippage: 滑点
            initial_capital: 初始资金
        """
        self.mode = mode
        self.commission_rate = commission_rate
        self.slippage = slippage
        self.initial_capital = initial_capital

        # 运行状态
        self.cash = initial_capital
        self.positions: Dict[str, Position] = {}
        self.signals_history: List[Signal] = []
        self.trades_history: List[Dict] = []

    @abstractmethod
    def should_trade(
        self,
        date: str,
        context: ExecutionContext
    ) -> bool:
        """
        判断是否交易日

        Args:
            date: 当前日期
            context: 执行上下文

        Returns:
            bool: 是否执行交易
        """
        pass

    @abstractmethod
    def generate_signals(
        self,
        date: str,
        context: ExecutionContext,
        strategy: Any,
        data: Dict[str, pd.DataFrame]
    ) -> List[Signal]:
        """
        生成交易信号

        Args:
            date: 当前日期
            context: 执行上下文
            strategy: 策略实例
            data: 股票数据

        Returns:
            List[Signal]: 交易信号列表
        """
        pass

    def execute_signals(
        self,
        signals: List[Signal],
        prices: Dict[str, float]
    ) -> List[Dict]:
        """
        执行交易信号

        Args:
            signals: 交易信号列表
            prices: 当前价格

        Returns:
            List[Dict]: 交易记录
        """
        trades = []

        # 按优先级排序
        sorted_signals = sorted(signals, key=lambda s: s.priority)

        for signal in sorted_signals:
            if signal.code not in prices:
                continue

            price = prices[signal.code]

            if signal.signal_type == SignalType.BUY:
                trade = self._execute_buy(signal, price)
                if trade:
                    trades.append(trade)
            elif signal.signal_type == SignalType.SELL:
                trade = self._execute_sell(signal, price)
                if trade:
                    trades.append(trade)
            elif signal.signal_type == SignalType.REBALANCE:
                trade = self._execute_rebalance(signal, price)
                if trade:
                    trades.append(trade)

        return trades

    def _execute_buy(self, signal: Signal, price: float) -> Optional[Dict]:
        """执行买入"""
        target_value = signal.target_weight * self._get_portfolio_value({signal.code: price})
        current_value = self.positions.get(signal.code, Position(code=signal.code, entry_price=0, entry_date="", shares=0)).shares * price
        buy_value = target_value - current_value

        if buy_value <= 0:
            return None

        # 考虑滑点和佣金
        buy_price = price * (1 + self.slippage)
        max_buy_value = min(buy_value, self.cash * 0.95)

        if max_buy_value <= 0:
            return None

        shares = int(max_buy_value / buy_price / 100) * 100
        if shares <= 0:
            return None

        cost = shares * buy_price
        commission = cost * self.commission_rate
        total_cost = cost + commission

        self.cash -= total_cost

        if signal.code in self.positions:
            # 加仓
            pos = self.positions[signal.code]
            total_cost_basis = pos.entry_price * pos.shares + buy_price * shares
            pos.shares += shares
            pos.entry_price = total_cost_basis / pos.shares
        else:
            # 新建仓
            self.positions[signal.code] = Position(
                code=signal.code,
                entry_price=buy_price,
                entry_date=signal.date,
                shares=shares
            )

        return {
            'date': signal.date,
            'code': signal.code,
            'action': 'BUY',
            'price': buy_price,
            'shares': shares,
            'amount': cost,
            'commission': commission,
            'reason': signal.reason
        }

    def _execute_sell(self, signal: Signal, price: float) -> Optional[Dict]:
        """执行卖出"""
        if signal.code not in self.positions:
            return None

        position = self.positions[signal.code]

        # 确定卖出数量
        if signal.target_weight == 0:
            # 清仓
            sell_shares = position.shares
        else:
            # 减仓到目标权重
            target_value = signal.target_weight * self._get_portfolio_value({signal.code: price})
            current_value = position.shares * price
            sell_value = current_value - target_value
            sell_shares = int(sell_value / price / 100) * 100

        sell_shares = min(sell_shares, position.shares)
        if sell_shares <= 0:
            return None

        # 考虑滑点和佣金
        sell_price = price * (1 - self.slippage)
        amount = sell_shares * sell_price
        commission = amount * self.commission_rate
        net_amount = amount - commission

        self.cash += net_amount
        position.shares -= sell_shares

        if position.shares == 0:
            del self.positions[signal.code]

        return {
            'date': signal.date,
            'code': signal.code,
            'action': 'SELL',
            'price': sell_price,
            'shares': sell_shares,
            'amount': amount,
            'commission': commission,
            'reason': signal.reason
        }

    def _execute_rebalance(self, signal: Signal, price: float) -> Optional[Dict]:
        """执行再平衡"""
        weight_diff = signal.target_weight - signal.current_weight

        if abs(weight_diff) < 0.01:  # 小于1%不调整
            return None

        if weight_diff > 0:
            # 买入
            return self._execute_buy(signal, price)
        else:
            # 卖出
            signal_copy = Signal(
                date=signal.date,
                code=signal.code,
                signal_type=SignalType.SELL,
                target_weight=signal.target_weight,
                current_weight=signal.current_weight,
                price=signal.price,
                reason=signal.reason
            )
            return self._execute_sell(signal_copy, price)

    def _get_portfolio_value(self, prices: Dict[str, float]) -> float:
        """计算组合价值"""
        positions_value = sum(
            pos.shares * prices.get(code, 0)
            for code, pos in self.positions.items()
        )
        return self.cash + positions_value

    def get_context(self, date: str, prices: Dict[str, float]) -> ExecutionContext:
        """获取当前执行上下文"""
        portfolio_value = self._get_portfolio_value(prices)

        # 更新持仓权重
        for code, pos in self.positions.items():
            pos.current_price = prices.get(code, 0)
            if portfolio_value > 0:
                pos.current_weight = pos.shares * pos.current_price / portfolio_value
            else:
                pos.current_weight = 0

        return ExecutionContext(
            date=date,
            cash=self.cash,
            positions=self.positions.copy(),
            portfolio_value=portfolio_value
        )

    def reset(self):
        """重置状态"""
        self.cash = self.initial_capital
        self.positions.clear()
        self.signals_history.clear()
        self.trades_history.clear()
