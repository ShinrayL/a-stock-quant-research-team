# Quant Framework v2.0 部署说明

## 目录结构

```
~/.claude/skills/a-stock-quant-research-team/
├── SKILL.md                          # Skill 文档（已更新）
├── data/                             # 历史数据（已复制 25 只股票）
├── references/                       # 角色技能文档
└── src/quant_framework/              # 量化框架代码
    ├── core/                         # 核心抽象层
    ├── data/                         # 数据层
    ├── factors/                      # 因子库
    ├── strategies/                   # 策略实现
    ├── execution/                    # 执行引擎
    ├── backtest/                     # 回测引擎
    ├── utils/                        # 工具函数
    ├── cli/                          # 命令行工具
    ├── examples/                     # 使用示例
    ├── README.md                     # 框架文档
    └── requirements.txt              # 依赖列表
```

## 验证结果

✅ **模块导入测试**: 全部通过
- Core 模块: Factor/Strategy/DataRouter/ExecutionEngine
- Data 模块: LocalDataSource
- Factors 模块: 8 个因子全部可用
- Strategies 模块: 3 个预置策略
- Execution 模块: BiWeeklyDailyEngine
- Backtest 模块: BacktestEngine/BacktestResults

✅ **功能测试**: 通过
- 数据源: 25 只股票可用
- 策略: DeepValue/GrowthMomentum/VQM
- 执行引擎: 双周选股+每日调仓
- 数据路由: 本地数据源注册成功

## 使用方法

### Python 代码中使用

```python
import sys
sys.path.insert(0, '~/.claude/skills/a-stock-quant-research-team/src/quant_framework')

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
execution = BiWeeklyDailyEngine(
    selection_freq=10,  # 双周选股
    stop_loss=0.15,     # 15%止损
    stop_gain=0.30      # 30%止盈
)

# 运行回测
engine = BacktestEngine(router, strategy, execution)
results = engine.run(
    start_date="20240301",
    end_date="20250301",
    stock_codes=["600519.SH", "000858.SZ"]
)

results.print_summary()
```

### 命令行使用

```bash
cd ~/.claude/skills/a-stock-quant-research-team/src/quant_framework

# 深度价值策略回测
python -m cli.main deep_value --start-date 20240301 --end-date 20250301

# 成长动量策略回测
python -m cli.main growth_momentum --data-dir ./data

# 指定股票池
python -m cli.main vqm --stocks sh600519 sz000858 --capital 1000000
```

## 预置策略

| 策略 | 描述 | 因子权重 |
|------|------|----------|
| DeepValue | 深度价值 | PE(35%) + PB(35%) + Dividend(30%) |
| GrowthMomentum | 成长动量 | Growth(50%) + Momentum(40%) + ROE(10%) |
| VQM | 均衡配置 | Value(35%) + Quality(35%) + Momentum(30%) |

## 扩展开发

### 添加新因子

1. 在 `factors/` 下创建新文件
2. 继承 `Factor` 基类
3. 实现 `calculate` 方法

### 添加新策略

1. 在 `strategies/` 下创建新文件
2. 继承 `Strategy` 基类
3. 注册因子并配置权重

### 添加新数据源

1. 继承 `DataSource` 基类
2. 实现 `fetch` 方法
3. 注册到 `DataRouter`

## 与原代码的关系

- **原代码**: `/Users/lixinrui/Desktop/quant/` 保持不变
- **新框架**: `~/.claude/skills/a-stock-quant-research-team/src/quant_framework/`
- **数据共享**: 已复制到 `data/` 目录

新旧代码可并存，逐步迁移验证。

## 版本信息

- **框架版本**: v2.0.0
- **完成日期**: 2026-03-19
- **Python版本**: 3.x
- **依赖**: pandas, numpy

## 下一步建议

1. **功能测试**: 运行示例回测验证策略效果
2. **性能优化**: 添加缓存机制提高数据加载速度
3. **数据源扩展**: 接入 MCP 实时数据源
4. **可视化**: 添加回测结果图表展示
5. **参数优化**: 实现参数敏感性分析工具
