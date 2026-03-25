"""
BacktestEngine - 回测引擎主类

整合数据、策略、执行引擎，运行完整回测流程。
"""

from typing import Dict, List, Optional, Any
from datetime import datetime
import pandas as pd
import statistics

from core.data_router import DataRouter, DataRequirement
from core.strategy import Strategy
from execution.biweekly_daily import BiWeeklyDailyEngine
from utils.helpers import get_trading_days, calculate_max_drawdown, calculate_sharpe_ratio
from backtest.results import BacktestResults


class BacktestEngine:
    """
    回测引擎主类

    整合数据、策略、执行引擎，运行完整回测流程。

    Example:
        # 配置数据源
        router = DataRouter()
        router.register_source("local", local_source, DataPriority.LOCAL)

        # 配置策略
        strategy = DeepValueStrategy()

        # 配置执行引擎
        execution = BiWeeklyDailyEngine()

        # 运行回测
        engine = BacktestEngine(router, strategy, execution)
        results = engine.run(
            start_date="20240101",
            end_date="20241231",
            stock_codes=["600519.SH", "000858.SZ"]
        )
    """

    def __init__(
        self,
        data_router: DataRouter,
        strategy: Strategy,
        execution_engine: BiWeeklyDailyEngine,
        benchmark_code: Optional[str] = None
    ):
        """
        初始化回测引擎

        Args:
            data_router: 数据路由器
            strategy: 策略实例
            execution_engine: 执行引擎实例
            benchmark_code: 基准指数代码
        """
        self.data_router = data_router
        self.strategy = strategy
        self.execution = execution_engine
        self.benchmark_code = benchmark_code

        # 回测状态
        self.trading_days: List[str] = []
        self.weekly_values: List[Dict] = []

    def run(
        self,
        start_date: str,
        end_date: str,
        stock_codes: List[str],
        **kwargs
    ) -> BacktestResults:
        """
        运行回测

        Args:
            start_date: 开始日期 (YYYYMMDD)
            end_date: 结束日期 (YYYYMMDD)
            stock_codes: 股票代码列表

        Returns:
            BacktestResults: 回测结果
        """
        print(f"\n{'='*60}")
        print(f"开始回测: {self.strategy.config.name}")
        print(f"回测周期: {start_date} ~ {end_date}")
        print(f"股票池: {len(stock_codes)} 只")
        print(f"{'='*60}\n")

        # 1. 获取交易日
        self.trading_days = get_trading_days(start_date, end_date)
        print(f"交易日: {len(self.trading_days)} 天")

        # 2. 获取历史数据
        print("\n加载历史数据...")
        data_requirement = DataRequirement(
            fields=self.strategy.get_data_requirements(),
            frequency="daily",
            start_date=start_date,
            end_date=end_date
        )
        historical_data = self.data_router.fetch(data_requirement, stock_codes)
        print(f"加载完成: {len(historical_data)} 只股票")

        # 3. 重置执行引擎
        self.execution.reset()
        self.weekly_values = []

        # 4. 逐日回测
        print("\n开始回测...")
        for i, date in enumerate(self.trading_days):
            self._process_day(date, historical_data, i)

        # 5. 计算绩效
        results = self._calculate_results()

        print(f"\n{'='*60}")
        print("回测完成!")
        print(f"{'='*60}")

        return results

    def _process_day(
        self,
        date: str,
        historical_data: Dict[str, pd.DataFrame],
        day_idx: int
    ):
        """处理单个交易日"""
        # 获取当日价格
        prices = {}
        day_data = {}

        for code, df in historical_data.items():
            # 确保索引唯一
            df = df.reset_index(drop=True)
            # 使用 query 避免重复标签问题
            mask = df['date'] == date
            day_rows = df[mask.values]
            if not day_rows.empty:
                prices[code] = day_rows.iloc[-1]['close']
                mask_hist = df['date'] <= date
                day_data[code] = df[mask_hist.values].copy()  # 截至当日的所有数据

        if not prices:
            return

        # 获取执行上下文
        context = self.execution.get_context(date, prices)

        # 判断是否需要交易
        if self.execution.should_trade(date, context):
            # 生成交易信号
            signals = self.execution.generate_signals(
                date, context, self.strategy, day_data
            )

            # 执行信号
            if signals:
                trades = self.execution.execute_signals(signals, prices)
                self.execution.trades_history.extend(trades)

        # 记录组合价值（周末或最后一天）
        if self._is_week_end(day_idx) or day_idx == len(self.trading_days) - 1:
            portfolio_value = self.execution._get_portfolio_value(prices)

            weekly_return = 0
            if self.weekly_values:
                prev_value = self.weekly_values[-1]['value']
                if prev_value > 0:
                    weekly_return = (portfolio_value - prev_value) / prev_value

            self.weekly_values.append({
                'date': date,
                'value': portfolio_value,
                'weekly_return': weekly_return
            })

    def _is_week_end(self, day_idx: int) -> bool:
        """判断是否周结束"""
        if day_idx >= len(self.trading_days) - 1:
            return True

        current_date = datetime.strptime(self.trading_days[day_idx], "%Y%m%d")
        next_date = datetime.strptime(self.trading_days[day_idx + 1], "%Y%m%d")

        return next_date.weekday() < current_date.weekday()  # 跨周

    def _calculate_results(self) -> BacktestResults:
        """计算回测结果"""
        if not self.weekly_values:
            raise ValueError("没有回测数据")

        initial_value = self.execution.initial_capital
        final_value = self.weekly_values[-1]['value']
        total_return = (final_value - initial_value) / initial_value

        # 年化收益
        weeks = len(self.weekly_values)
        years = weeks / 52
        annualized_return = (1 + total_return) ** (1 / years) - 1 if years > 0 else 0

        # 周收益序列
        weekly_rets = [w['weekly_return'] for w in self.weekly_values[1:]]

        # 波动率
        volatility = statistics.stdev(weekly_rets) * (52 ** 0.5) if len(weekly_rets) > 1 else 0

        # 最大回撤
        values = [w['value'] for w in self.weekly_values]
        max_dd, _, _ = calculate_max_drawdown(values)

        # 夏普比率
        sharpe = calculate_sharpe_ratio(weekly_rets)

        return BacktestResults(
            strategy_name=self.strategy.config.name,
            start_date=self.trading_days[0],
            end_date=self.trading_days[-1],
            initial_capital=initial_value,
            final_value=final_value,
            total_return=total_return,
            annualized_return=annualized_return,
            max_drawdown=max_dd,
            sharpe_ratio=sharpe,
            volatility=volatility,
            total_trades=len(self.execution.trades_history),
            trades=self.execution.trades_history,
            weekly_returns=self.weekly_values,
            metadata={
                'selection_dates': self.execution.selection_dates,
                'final_positions': list(self.execution.positions.keys())
            }
        )
