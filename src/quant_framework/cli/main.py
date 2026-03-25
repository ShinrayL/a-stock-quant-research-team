"""
CLI 主模块 - 命令行回测工具
"""

import argparse
import os
import sys
from datetime import datetime, timedelta

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.data_router import DataRouter, DataPriority
from core.strategy import Strategy
from data.local_source import LocalDataSource
from execution.biweekly_daily import BiWeeklyDailyEngine
from backtest.engine import BacktestEngine
from strategies import DeepValueStrategy, GrowthMomentumStrategy, VQMStrategy


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description='Quant Framework - 量化回测工具'
    )

    parser.add_argument(
        'strategy',
        choices=['deep_value', 'growth_momentum', 'vqm'],
        help='策略类型'
    )

    parser.add_argument(
        '--start-date',
        type=str,
        default=(datetime.now() - timedelta(days=365)).strftime('%Y%m%d'),
        help='开始日期 (YYYYMMDD)'
    )

    parser.add_argument(
        '--end-date',
        type=str,
        default=datetime.now().strftime('%Y%m%d'),
        help='结束日期 (YYYYMMDD)'
    )

    parser.add_argument(
        '--data-dir',
        type=str,
        default='./historical_data',
        help='历史数据目录'
    )

    parser.add_argument(
        '--capital',
        type=float,
        default=1_000_000,
        help='初始资金'
    )

    parser.add_argument(
        '--output',
        type=str,
        default=None,
        help='输出结果文件路径'
    )

    parser.add_argument(
        '--stocks',
        type=str,
        nargs='+',
        default=None,
        help='股票代码列表 (如 sh600519 sz000858)'
    )

    return parser.parse_args()


def get_strategy(strategy_name: str) -> Strategy:
    """获取策略实例"""
    strategies = {
        'deep_value': DeepValueStrategy,
        'growth_momentum': GrowthMomentumStrategy,
        'vqm': VQMStrategy
    }

    if strategy_name not in strategies:
        raise ValueError(f"未知策略: {strategy_name}")

    return strategies[strategy_name]()


def run_backtest_cli():
    """运行回测 CLI"""
    args = parse_args()

    # 检查数据目录
    if not os.path.exists(args.data_dir):
        print(f"错误: 数据目录不存在: {args.data_dir}")
        sys.exit(1)

    # 配置数据源
    print(f"加载数据源: {args.data_dir}")
    local_source = LocalDataSource(args.data_dir)

    router = DataRouter()
    router.register_source("local", local_source, DataPriority.LOCAL)

    # 获取股票列表
    if args.stocks:
        stock_codes = args.stocks
    else:
        stock_codes = local_source.list_available_stocks()

    if not stock_codes:
        print("错误: 没有可用的股票数据")
        sys.exit(1)

    print(f"股票池: {len(stock_codes)} 只")

    # 配置策略
    strategy = get_strategy(args.strategy)
    print(f"策略: {strategy.config.name}")

    # 配置执行引擎
    execution = BiWeeklyDailyEngine(
        initial_capital=args.capital,
        selection_freq=10,
        stop_loss=0.15,
        stop_gain=0.30
    )

    # 运行回测
    engine = BacktestEngine(router, strategy, execution)
    results = engine.run(
        start_date=args.start_date,
        end_date=args.end_date,
        stock_codes=stock_codes
    )

    # 打印结果
    results.print_summary()

    # 保存结果
    if args.output:
        results.to_json(args.output)
        print(f"\n结果已保存: {args.output}")


if __name__ == '__main__':
    run_backtest_cli()
