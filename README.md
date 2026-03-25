# A股量化投资研究团队 Agent 系统

一套完整的 A 股量化投资研究团队 Agent 角色定义和工作流程，用于指导 Claude 在量化金融分析场景下的工作。

## 功能特性

- **6个专业角色**：金融数据分析师、行业研究员、市场情绪分析师、策略专家、技术开发工程师、主管
- **完整工作流**：个股深度研究、每日市场监控、突发事件响应
- **量化框架 v2.0**：模块化架构，支持多策略、多数据源、混合频率执行
- **预置策略**：深度价值、成长动量、VQM 均衡配置

## 快速开始

### 环境要求

- Python 3.8+
- pandas, numpy 等依赖（见 requirements.txt）

### 安装

```bash
# 克隆仓库
git clone <your-repo-url>
cd a-stock-quant-research-team

# 安装依赖
pip install -r src/quant_framework/requirements.txt
```

### 配置环境变量

```bash
# 复制环境变量示例文件
cp .env.example .env

# 编辑 .env 文件，填入你的 API Key（可选，仅在使用妙想数据源时需要）
# MX_APIKEY=your_api_key_here
```

### 使用示例

#### 1. 运行回测示例

```bash
cd src/quant_framework
python examples/backtest_example.py
```

#### 2. 使用 CLI 工具

```bash
cd src/quant_framework

# 深度价值策略回测
python -m cli.main deep_value --start-date 20240301 --end-date 20250301

# 成长动量策略回测
python -m cli.main growth_momentum --data-dir ../../data

# 指定股票池
python -m cli.main vqm --stocks sh600519 sz000858 --capital 1000000
```

#### 3. 程序化使用

```python
import sys
sys.path.insert(0, './src/quant_framework')

from core.data_router import DataRouter, DataPriority
from data.local_source import LocalDataSource
from strategies.deep_value import DeepValueStrategy
from execution.biweekly_daily import BiWeeklyDailyEngine
from backtest.engine import BacktestEngine

# 配置数据源
router = DataRouter()
router.register_source("local", LocalDataSource("./data"), DataPriority.LOCAL)

# 配置策略
strategy = DeepValueStrategy(max_positions=20)
execution = BiWeeklyDailyEngine(
    selection_freq=10,
    stop_loss=0.15,
    stop_gain=0.30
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

## 项目结构

```
.
├── SKILL.md              # Skill 定义文档（Claude 技能入口）
├── README.md             # 本文件
├── LICENSE               # MIT 许可证
├── .env.example          # 环境变量示例
├── .gitignore            # Git 忽略文件
├── requirements.txt      # 项目依赖
├── references/           # 角色技能文档
│   ├── 金融分析师.md
│   ├── 行业研究员.md
│   ├── 市场情绪分析师.md
│   ├── 策略专家.md
│   ├── 技术专家.md
│   ├── 主管.md
│   └── 数据源说明.md
├── src/
│   └── quant_framework/  # 量化框架 v2.0
│       ├── core/         # 核心抽象层
│       ├── data/         # 数据源
│       ├── factors/      # 因子库
│       ├── strategies/   # 策略实现
│       ├── execution/    # 执行引擎
│       ├── backtest/     # 回测引擎
│       ├── cli/          # 命令行工具
│       ├── examples/     # 使用示例
│       ├── README.md     # 框架详细文档
│       └── requirements.txt  # 框架依赖
└── data/                 # 示例数据（JSON 格式股票历史数据）
```

## 数据源

### MCP Stock SDK（实时行情）

通过 Claude Code 的 MCP 服务器配置使用。支持以下功能：

- `get_a_share_quotes` - 获取A股实时行情
- `get_hk_quotes` - 获取港股实时行情
- `get_us_quotes` - 获取美股实时行情
- `get_history_kline` - 获取历史K线数据
- `get_kline_with_indicators` - 获取带技术指标的K线
- `get_fund_flow` - 获取资金流向
- `search_stock` - 股票搜索
- `get_industry_list` / `get_industry_constituents` - 行业板块数据
- `get_concept_list` / `get_concept_constituents` - 概念板块数据

### 妙想数据源（东方财富）

需要申请 API Key：
- 访问东方财富妙想 Skills 页面
- 申请 API Key
- 设置环境变量 `MX_APIKEY`

## 预置策略

| 策略 | 因子权重 | 特点 |
|------|----------|------|
| DeepValue | PE(35%) + PB(35%) + Dividend(30%) | 深度价值，适合价值投资 |
| GrowthMomentum | Growth(50%) + Momentum(40%) + ROE(10%) | 成长动量，适合趋势投资 |
| VQM | Value(35%) + Quality(35%) + Momentum(30%) | 均衡配置，风险分散 |

## 开发指南

### 添加新因子

```python
from core.factor import Factor, FactorResult

class MyFactor(Factor):
    def calculate(self, stock_data, date, **kwargs):
        # 计算因子得分
        score = ...
        return FactorResult(score=score, raw_value=..., metadata={...})
```

### 添加新策略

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

## 免责声明

本项目仅供学习和研究使用，不构成任何投资建议。投资有风险，入市需谨慎。

## License

MIT License - 详见 [LICENSE](LICENSE) 文件

## 版本历史

- **v2.0.0** (2026-03-19): 重构为模块化架构，支持混合频率执行
- **v1.0.0**: 初始版本，基础 Agent 角色定义
