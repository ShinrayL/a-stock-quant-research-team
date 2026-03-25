"""
BiWeeklyDailyEngine - 双周选股 + 每日调仓执行引擎

核心逻辑:
- 每10个交易日重新选股 (TOP20)
- 每日检查: 止损/止盈/权重偏离
- 支持延迟调仓和分批执行
"""

from typing import Dict, List, Optional, Any
from datetime import datetime
import pandas as pd

from core.execution import (
    ExecutionEngine, ExecutionContext, Signal, SignalType, ExecutionMode
)
from core.strategy import Strategy


class BiWeeklyDailyEngine(ExecutionEngine):
    """
    双周选股 + 每日调仓执行引擎

    执行逻辑 (按优先级):
    P0: 止损止盈检查
    P1: 持仓是否仍在TOP20
    P2: 新入选股票建仓
    P3: 权重再平衡

    Args:
        selection_freq: 选股频率（交易日，默认10=双周）
        stop_loss: 止损线（默认15%）
        stop_gain: 止盈线（默认30%）
        weight_threshold: 权重偏离阈值（默认3%）
        rebalance_delay: 延迟调仓天数（默认2天）
    """

    def __init__(
        self,
        initial_capital: float = 1_000_000.0,
        commission_rate: float = 0.001,
        slippage: float = 0.001,
        selection_freq: int = 10,
        stop_loss: float = 0.15,
        stop_gain: float = 0.30,
        weight_threshold: float = 0.03,
        rebalance_delay: int = 2
    ):
        super().__init__(
            mode=ExecutionMode.BACKTEST,
            commission_rate=commission_rate,
            slippage=slippage,
            initial_capital=initial_capital
        )

        # 混合频率参数
        self.selection_freq = selection_freq
        self.stop_loss = stop_loss
        self.stop_gain = stop_gain
        self.weight_threshold = weight_threshold
        self.rebalance_delay = rebalance_delay

        # 状态跟踪
        self.target_portfolio: Dict[str, float] = {}
        self.weight_deviation_days: Dict[str, int] = {}
        self.selection_dates: List[str] = []
        self.last_selection_date: Optional[str] = None

    def should_trade(
        self,
        date: str,
        context: ExecutionContext
    ) -> bool:
        """
        判断是否需要交易

        每日都检查，但只在特定条件下执行
        """
        return True  # 每日都检查

    def generate_signals(
        self,
        date: str,
        context: ExecutionContext,
        strategy: Strategy,
        data: Dict[str, pd.DataFrame]
    ) -> List[Signal]:
        """
        生成交易信号

        优先级:
        P0: 止损止盈
        P1: 选股日更新目标组合
        P2: 持仓检查（是否在TOP20）
        P3: 建仓新入选股票
        P4: 权重再平衡
        """
        signals = []
        prices = {code: df.iloc[-1]['close'] if not df.empty else 0
                  for code, df in data.items()}

        # P0: 检查止损止盈
        stop_signals = self._check_stop_loss_gain(date, prices)
        signals.extend(stop_signals)

        # P1: 选股日更新目标组合
        if self._is_selection_day(date):
            self._update_target_portfolio(date, strategy, data)

        # P2: 检查持仓是否仍在TOP20
        removal_signals = self._check_removals(date, prices)
        signals.extend(removal_signals)

        # P3: 建仓新入选股票
        new_position_signals = self._check_new_positions(date, prices)
        signals.extend(new_position_signals)

        # P4: 权重再平衡
        rebalance_signals = self._check_rebalance(date, prices)
        signals.extend(rebalance_signals)

        return signals

    def _is_selection_day(self, date: str) -> bool:
        """判断是否为选股日"""
        if not self.selection_dates:
            return True  # 第一天默认选股

        last_date = datetime.strptime(self.last_selection_date, "%Y%m%d")
        current_date = datetime.strptime(date, "%Y%m%d")

        # 计算交易日差（简化处理，实际应该使用交易日历）
        days_diff = (current_date - last_date).days

        # 大致判断（假设每周5个交易日）
        trading_days = days_diff * 5 / 7

        return trading_days >= self.selection_freq

    def _update_target_portfolio(
        self,
        date: str,
        strategy: Strategy,
        data: Dict[str, pd.DataFrame]
    ):
        """更新目标组合"""
        # 选股
        selected = strategy.select_stocks(data, date)

        # 设置目标权重（等权）
        if selected:
            weight = 1.0 / len(selected)
            self.target_portfolio = {s.code: weight for s in selected}
        else:
            self.target_portfolio = {}

        self.last_selection_date = date
        self.selection_dates.append(date)

        print(f"[{date}] 选股更新: TOP{len(selected)} = {[s.code for s in selected]}")

    def _check_stop_loss_gain(
        self,
        date: str,
        prices: Dict[str, float]
    ) -> List[Signal]:
        """检查止损止盈"""
        signals = []

        for code, position in self.positions.items():
            if code not in prices or prices[code] <= 0:
                continue

            current_price = prices[code]
            entry_price = position.entry_price

            if entry_price <= 0:
                continue

            pnl_ratio = (current_price - entry_price) / entry_price

            if pnl_ratio < -self.stop_loss:
                # 止损
                signals.append(Signal(
                    date=date,
                    code=code,
                    signal_type=SignalType.STOP_LOSS,
                    target_weight=0,
                    current_weight=position.current_weight,
                    price=current_price,
                    reason=f"止损: {pnl_ratio:.1%}",
                    priority=0
                ))
            elif pnl_ratio > self.stop_gain:
                # 止盈
                signals.append(Signal(
                    date=date,
                    code=code,
                    signal_type=SignalType.STOP_GAIN,
                    target_weight=0,
                    current_weight=position.current_weight,
                    price=current_price,
                    reason=f"止盈: {pnl_ratio:.1%}",
                    priority=0
                ))

        return signals

    def _check_removals(
        self,
        date: str,
        prices: Dict[str, float]
    ) -> List[Signal]:
        """检查需要清仓的股票（不在TOP20）"""
        signals = []

        if not self.target_portfolio:
            return signals

        for code, position in self.positions.items():
            if code not in self.target_portfolio:
                signals.append(Signal(
                    date=date,
                    code=code,
                    signal_type=SignalType.SELL,
                    target_weight=0,
                    current_weight=position.current_weight,
                    price=prices.get(code, 0),
                    reason="跌出TOP20",
                    priority=1
                ))

        return signals

    def _check_new_positions(
        self,
        date: str,
        prices: Dict[str, float]
    ) -> List[Signal]:
        """检查新入选股票建仓"""
        signals = []

        if not self.target_portfolio:
            return signals

        # 计算剩余仓位
        available_slots = 20 - len(self.positions)  # max_positions=20

        for code, target_weight in self.target_portfolio.items():
            if code in self.positions:
                continue

            if available_slots <= 0:
                break

            if code in prices and prices[code] > 0:
                signals.append(Signal(
                    date=date,
                    code=code,
                    signal_type=SignalType.BUY,
                    target_weight=target_weight,
                    current_weight=0,
                    price=prices[code],
                    reason="新入选TOP20",
                    priority=2
                ))
                available_slots -= 1

        return signals

    def _check_rebalance(
        self,
        date: str,
        prices: Dict[str, float]
    ) -> List[Signal]:
        """检查权重再平衡"""
        signals = []

        if not self.target_portfolio:
            return signals

        for code, position in self.positions.items():
            if code not in self.target_portfolio:
                continue

            target_weight = self.target_portfolio[code]
            current_weight = position.current_weight

            deviation = abs(current_weight - target_weight)

            if deviation > self.weight_threshold:
                self.weight_deviation_days[code] = self.weight_deviation_days.get(code, 0) + 1

                if self.weight_deviation_days[code] >= self.rebalance_delay:
                    signals.append(Signal(
                        date=date,
                        code=code,
                        signal_type=SignalType.REBALANCE,
                        target_weight=target_weight,
                        current_weight=current_weight,
                        price=prices.get(code, 0),
                        reason=f"权重偏离 {deviation:.1%} 持续 {self.weight_deviation_days[code]} 天",
                        priority=3
                    ))
                    self.weight_deviation_days[code] = 0
            else:
                self.weight_deviation_days[code] = 0

        return signals
