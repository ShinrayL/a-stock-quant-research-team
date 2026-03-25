# Quant Framework v2.0

模块化量化投资框架 - 支持多策略、多数据源、混合频率执行。

## 架构概览

```
quant_framework/
├── core/              # 核心抽象层
│   ├── factor.py      # Factor 基类
│   ├── strategy.py    # Strategy 基类
│   ├── data_router.py # 数据路由中心
│   └── execution.py   # 执行引擎抽象
├── data/              # 数据层
│   ├── local_source.py    # 本地数据源
│   └── mcp_source.py      # MCP 数据源
├── factors/           # 因子库
│   ├── value/         # 价值因子 (PE/PB/Dividend)
│   ├── momentum/      # 动量因子 (Price/Volume/Turnover)
│   └── quality/       # 质量因子 (ROE/Growth)
├── strategies/        # 策略实现
│   ├── deep_value.py
│   ├── growth_momentum.py
│   └── vqm_strategy.py
├── execution/         # 执行引擎
│   └── biweekly_daily.py  # 双周选股+每日调仓
├── backtest/          # 回测引擎
│   ├── engine.py
│   └── results.py
├── utils/             # 工具函数
├── cli/               # 命令行工具
└── examples/          # 使用示例
```

## 快速开始

### 1. 运行回测示例

```bash
# 进入框架目录
cd ~/.claude/skills/a-stock-quant-research-team/src/quant_framework

# 运行示例
python examples/backtest_example.py
```

### 2. 使用 CLI 工具

```bash
# 深度价值策略回测
python -m cli.main deep_value --start-date 20240301 --end-date 20250301

# 成长动量策略回测
python -m cli.main growth_momentum --data-dir ./historical_data

# 指定股票池
python -m cli.main vqm --stocks sh600519 sz000858 --capital 1000000
```

### 3. 程序化使用

```python
from core.data_router import DataRouter, DataPriority
from data.local_source import LocalDataSource
from strategies.deep_value import DeepValueStrategy
from execution.biweekly_daily import BiWeeklyDailyEngine
from backtest.engine import BacktestEngine

# 配置数据源
router = DataRouter()
router.register_source("local", LocalDataSource("./data"), DataPriority.LOCAL)

# 配置策略和执行引擎
strategy = DeepValueStrategy(max_positions=20)
execution = BiWeeklyDailyEngine(selection_freq=10, stop_loss=0.15)

# 运行回测
engine = BacktestEngine(router, strategy, execution)
results = engine.run(
    start_date="20240301",
    end_date="20250301",
    stock_codes=["600519.SH", "000858.SZ"]
)

# 查看结果
results.print_summary()
```

## 核心概念

### Factor (原子能力)

```python
from core.factor import Factor, FactorResult

class MyFactor(Factor):
    def calculate(self, stock_data, date, **kwargs):
        # 计算因子得分
        score = ...
        return FactorResult(score=score, raw_value=..., metadata={...})
```

### Strategy (因子组合)

```python
from core.strategy import Strategy, StrategyConfig

class MyStrategy(Strategy):
    def __init__(self):
        config = StrategyConfig(
            name="MyStrategy",
            factor_weights={"PE": 0.5, "ROE": 0.5},
            max_positions=20
        )
        super().__init__(config)
        self.register_factor(PEFactor(weight=0.5))
        self.register_factor(ROEFactor(weight=0.5))
```

### 混合频率执行

```python
from execution.biweekly_daily import BiWeeklyDailyEngine

execution = BiWeeklyDailyEngine(
    selection_freq=10,      # 每10个交易日选股
    stop_loss=0.15,         # 15%止损
    stop_gain=0.30,         # 30%止盈
    weight_threshold=0.03,  # 3%权重偏离阈值
    rebalance_delay=2       # 偏离2天才调仓
)
```

## 预置策略

| 策略 | 因子权重 | 特点 |
|------|----------|------|
| DeepValue | PE(35%) + PB(35%) + Dividend(30%) | 深度价值 |
| GrowthMomentum | Growth(50%) + Momentum(40%) + ROE(10%) | 成长动量 |
| VQM | Value(35%) + Quality(35%) + Momentum(30%) | 均衡配置 |

## 扩展开发

### 添加新因子

1. 继承 `Factor` 基类
2. 实现 `calculate` 方法
3. 在 `factors/` 目录下创建文件

### 添加新策略

1. 继承 `Strategy` 基类
2. 在 `__init__` 中注册因子
3. 实现 `get_data_requirements`

### 添加新数据源

1. 继承 `DataSource` 基类
2. 实现 `fetch` 方法
3. 注册到 `DataRouter`

## 版本历史

- **v2.0** (2026-03-19): 重构为模块化架构，支持混合频率执行
- **v1.0**: 原始版本，单一策略文件
