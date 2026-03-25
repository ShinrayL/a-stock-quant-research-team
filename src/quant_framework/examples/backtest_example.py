"""
回测示例 - 演示如何使用 Quant Framework 运行回测
"""

import sys
import os

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.data_router import DataRouter, DataPriority
from data.local_source import LocalDataSource
from strategies.deep_value import DeepValueStrategy
from execution.biweekly_daily import BiWeeklyDailyEngine
from backtest.engine import BacktestEngine


def main():
    """运行示例回测"""

    # 1. 配置数据源 - 使用相对路径，指向项目根目录的 data 文件夹
    # 获取当前文件所在目录，然后找到项目根目录的 data 文件夹
    current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(current_dir, "..", "..", "..", "data")
    data_dir = os.path.normpath(data_dir)

    if not os.path.exists(data_dir):
        print(f"数据目录不存在: {data_dir}")
        print("请确保 data/ 目录存在且包含股票数据文件")
        return

    local_source = LocalDataSource(data_dir)
    stock_codes = local_source.list_available_stocks()

    print(f"找到 {len(stock_codes)} 只股票")

    # 2. 配置数据路由
    router = DataRouter()
    router.register_source("local", local_source, DataPriority.LOCAL)

    # 3. 配置策略
    strategy = DeepValueStrategy(max_positions=20)

    # 4. 配置执行引擎
    execution = BiWeeklyDailyEngine(
        initial_capital=1_000_000,
        commission_rate=0.001,
        slippage=0.001,
        selection_freq=10,  # 双周选股
        stop_loss=0.15,     # 15%止损
        stop_gain=0.30      # 30%止盈
    )

    # 5. 运行回测
    engine = BacktestEngine(router, strategy, execution)

    results = engine.run(
        start_date="20240301",
        end_date="20250301",
        stock_codes=stock_codes[:10]  # 先用前10只测试
    )

    # 6. 输出结果
    results.print_summary()

    # 保存结果
    output_file = "backtest_result_example.json"
    results.to_json(output_file)
    print(f"\n结果已保存: {output_file}")


if __name__ == "__main__":
    main()
