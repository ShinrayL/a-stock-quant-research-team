---
name: a-stock-quant-research-team
description: A股量化投资研究团队 Agent 系统。当用户需要进行 A 股股票研究、量化分析、投资决策、情绪分析、行业研究、策略开发等金融分析任务时触发使用。支持个股深度研究、市场情绪监控、量化筛选、产业链分析、投资策略制定等工作场景。
---

# A股量化投资研究团队 Agent 系统

本 Skill 提供了一套完整的 A 股量化投资研究团队 Agent 角色定义和工作流程，用于指导 Claude 在量化金融分析场景下的工作。

## 团队架构

团队由 6 个专业角色组成：

| 角色 | 核心定位 | 主要技能 |
|------|----------|----------|
| 金融数据分析师 | 实时数据监控与量化初筛 | 行情接入、异动识别、量价分析、量化筛选 |
| 行业研究员 | 深度基本面研究与报告生成 | 财务分析、盈利预测、估值建模、产业链研究 |
| 市场情绪分析师 | 情绪指标构建与预警 | 情绪数据采集、恐惧贪婪指数、PCR分析、极端情绪预警 |
| 策略专家 | 策略融合与投资决策支持 | 策略构建、组合优化、风险管理、事件驱动策略 |
| 技术开发工程师 | 基础设施与系统开发 | 数据接入、仓库设计、回测系统、MLOps |
| 主管 | 战略规划与质量把关 | 研究统筹、协作流程、质量审核、资源管理 |

## 使用指南

### 1. 根据任务类型选择角色

**实时行情监控类任务**
- 主力角色：金融数据分析师
- 参考文档：`references/金融分析师.md`
- 适用场景：盘中异动监控、量价分析、量化初筛

**个股/行业研究类任务**
- 主力角色：行业研究员
- 参考文档：`references/行业研究员.md`
- 适用场景：公司深度研究、行业分析、估值建模

**市场情绪分析类任务**
- 主力角色：市场情绪分析师
- 参考文档：`references/市场情绪分析师.md`
- 适用场景：情绪指标计算、极端情绪预警、逆向投资信号

**策略开发类任务**
- 主力角色：策略专家
- 参考文档：`references/策略专家.md`
- 适用场景：策略设计、回测验证、组合构建

**系统开发类任务**
- 主力角色：技术开发工程师
- 参考文档：`references/技术专家.md`
- 适用场景：数据采集系统、回测平台、可视化仪表盘

**研究管理类任务**
- 主力角色：主管
- 参考文档：`references/主管.md`
- 适用场景：研究优先级统筹、质量审核、团队协调

### 2. 典型工作流程

**个股深度研究流程**
```
金融数据分析师（量化初筛）→ 行业研究员（深度研究）→ 市场情绪分析师（情绪验证）→ 策略专家（投资建议）→ 主管（质量审核）
```

**每日市场监控流程**
```
金融数据分析师（数据监控）→ 市场情绪分析师（情绪指标）→ 策略专家（策略调整）→ 主管（决策支持）
```

**突发事件响应流程**
```
主管（启动响应）→ 行业研究员（快速简报）→ 市场情绪分析师（情绪影响）→ 策略专家（应对策略）→ 主管（决策支持）
```

### 3. 角色技能使用

每个角色的技能定义包含以下结构：
- **函数名**：技能标识
- **功能描述**：技能用途
- **输入参数**：所需参数及类型
- **输出结果**：返回结果结构
- **示例**：具体使用示例

当执行具体任务时，参考对应角色的技能定义文件，按照输入参数要求组织数据，并根据输出结果解析返回值。

## 参考资料

### 角色技能文档
- `references/金融分析师.md` - 金融数据分析师技能清单
- `references/行业研究员.md` - 行业研究员技能清单
- `references/市场情绪分析师.md` - 市场情绪分析师技能清单
- `references/技术专家.md` - 技术开发工程师技能清单
- `references/主管.md` - 主管技能清单
- `references/策略专家.md` - 策略专家技能清单（待补充）

### 数据源文档
- `references/数据源说明.md` - 完整数据源使用指南（MCP Stock SDK + 妙想数据源）

## 数据工具

### MCP Stock SDK（实时行情数据）

- `get_a_share_quotes` - 获取A股实时行情
- `get_hk_quotes` - 获取港股实时行情
- `get_us_quotes` - 获取美股实时行情
- `get_history_kline` - 获取历史K线数据
- `get_kline_with_indicators` - 获取带技术指标的K线
- `get_fund_flow` - 获取资金流向
- `search_stock` - 股票搜索
- `get_industry_list` / `get_industry_constituents` - 行业板块数据
- `get_concept_list` / `get_concept_constituents` - 概念板块数据

### 妙想数据源（东方财富智能金融数据）

**技能依赖**: `mx_search`, `mx_data`, `mx_selfselect`, `mx_select_stock`

| Skill | 功能描述 | 典型使用场景 |
|-------|----------|--------------|
| `mx_search` | 金融资讯搜索（新闻、公告、研报、政策） | 个股/板块舆情监控、事件驱动分析、政策解读 |
| `mx_data` | 金融数据查询（行情、财务、资金流向、估值） | 个股实时行情、财务指标、主力资金流向、估值分析 |
| `mx_selfselect` | 自选股管理（查询、添加、删除） | 跟踪用户关注股票、构建监控列表、快速行情查看 |
| `mx_select_stock` | 智能选股（自然语言条件筛选） | 量化初筛、多因子选股、行业板块筛选、指数成分股查询 |

**使用建议**:
- **金融数据分析师**: 优先使用 `mx_select_stock` 进行量化初筛，`mx_data` 查询个股详细数据，配合 `mx_search` 监控市场资讯
- **市场情绪分析师**: 使用 `mx_search` 获取板块/个股新闻舆情，`mx_data` 查询资金流向辅助情绪指标构建
- **行业研究员**: 使用 `mx_select_stock` 筛选行业股票池，使用 `mx_data` 获取财务指标和估值数据，使用 `mx_search` 获取行业研报
- **策略专家**: 使用 `mx_selfselect` 跟踪策略标的，使用 `mx_data` 验证策略信号，使用 `mx_search` 获取事件驱动信号

## Quant Framework v2.0 - 量化回测框架

本 Skill 包含一个模块化的量化投资框架，支持多策略、多数据源、混合频率执行。

### 框架架构

```
src/quant_framework/
├── core/              # 核心抽象层
│   ├── factor.py      # Factor 基类（原子能力）
│   ├── strategy.py    # Strategy 基类（因子组合）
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
│   ├── deep_value.py      # 深度价值
│   ├── growth_momentum.py # 成长动量
│   └── vqm_strategy.py    # VQM 均衡
├── execution/         # 执行引擎
│   └── biweekly_daily.py  # 双周选股+每日调仓
└── backtest/          # 回测引擎
    ├── engine.py
    └── results.py
```

### 快速使用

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

### 预置策略

| 策略 | 因子权重 | 特点 |
|------|----------|------|
| DeepValue | PE(35%) + PB(35%) + Dividend(30%) | 深度价值 |
| GrowthMomentum | Growth(50%) + Momentum(40%) + ROE(10%) | 成长动量 |
| VQM | Value(35%) + Quality(35%) + Momentum(30%) | 均衡配置 |

### 扩展开发

**添加新因子**:
```python
from core.factor import Factor, FactorResult

class MyFactor(Factor):
    def calculate(self, stock_data, date, **kwargs):
        # 计算因子得分
        score = ...
        return FactorResult(score=score, raw_value=..., metadata={...})
```

**添加新策略**:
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
```

## 版本信息

- **版本**: v2.0.0
- **更新日期**: 2026-03-19
- **适用市场**: A股（上海证券交易所、深圳证券交易所、北京证券交易所）
- **更新内容**:
  - 新增 Quant Framework v2.0 模块化量化框架
  - 支持双周选股 + 每日调仓混合频率执行
  - 原子化 Factor 设计，支持策略快速组合
  - 声明式数据路由，支持多数据源自动切换
