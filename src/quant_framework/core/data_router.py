"""
DataRouter 模块 - 声明式数据路由

策略声明数据需求，DataRouter 自动选择最优数据源。
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime
from enum import Enum
import pandas as pd


class DataPriority(Enum):
    """数据源优先级"""
    MCP = 1      # MCP Stock SDK（实时）
    MX_DATA = 2  # 妙想金融数据（行情/财务/估值）
    MX = 3       # 妙想数据源（搜索/选股）
    LOCAL = 4    # 本地数据
    CACHE = 5    # 缓存


@dataclass
class DataRequirement:
    """数据需求声明"""
    fields: List[str]                          # 所需字段
    frequency: str = "daily"                   # 数据频率: daily/weekly/minute
    start_date: Optional[str] = None           # 开始日期
    end_date: Optional[str] = None             # 结束日期
    priority: List[DataPriority] = field(      # 数据源优先级
        default_factory=lambda: [
            DataPriority.CACHE,
            DataPriority.LOCAL,
            DataPriority.MCP
        ]
    )


class DataRouter:
    """
    数据路由中心 - 声明式数据获取

    策略声明数据需求，DataRouter 自动路由到最优数据源。
    支持多数据源优先级和故障转移。

    Example:
        router = DataRouter()
        router.register_source("mcp", mcp_source, priority=DataPriority.MCP)
        router.register_source("local", local_source, priority=DataPriority.LOCAL)

        # 策略声明需求
        requirement = DataRequirement(
            fields=["open", "high", "low", "close", "volume", "pe_ttm"],
            frequency="daily",
            start_date="20240101",
            end_date="20241231"
        )

        # 自动路由获取数据
        data = router.fetch(requirement, stock_codes=["600519", "000858"])
    """

    def __init__(self):
        self._sources: Dict[DataPriority, List[Any]] = {
            priority: [] for priority in DataPriority
        }
        self._source_names: Dict[str, Any] = {}
        self._cache: Dict[str, pd.DataFrame] = {}
        self._cache_ttl: Dict[str, datetime] = {}

    def register_source(
        self,
        name: str,
        source: Any,
        priority: DataPriority = DataPriority.LOCAL
    ):
        """
        注册数据源

        Args:
            name: 数据源名称
            source: 数据源实例
            priority: 数据源优先级
        """
        self._sources[priority].append(source)
        self._source_names[name] = source

    def fetch(
        self,
        requirement: DataRequirement,
        stock_codes: List[str],
        **kwargs
    ) -> Dict[str, pd.DataFrame]:
        """
        获取数据 - 自动路由

        Args:
            requirement: 数据需求
            stock_codes: 股票代码列表
            **kwargs: 额外参数

        Returns:
            Dict[str, pd.DataFrame]: {code: DataFrame}
        """
        results = {}
        missing_codes = stock_codes.copy()

        # 按优先级尝试各数据源
        for priority in requirement.priority:
            if not missing_codes:
                break

            if priority == DataPriority.CACHE:
                # 尝试缓存
                found, missing_codes = self._try_cache(missing_codes, requirement)
                results.update(found)
            else:
                # 尝试该优先级的所有数据源
                for source in self._sources.get(priority, []):
                    if not missing_codes:
                        break

                    try:
                        found, missing_codes = self._try_source(
                            source, missing_codes, requirement, **kwargs
                        )
                        results.update(found)

                        # 缓存新获取的数据
                        for code, data in found.items():
                            self._cache_data(code, data, requirement)
                    except Exception as e:
                        continue

        # 对缺失的股票返回空DataFrame
        for code in missing_codes:
            results[code] = pd.DataFrame()

        return results

    def _try_cache(
        self,
        codes: List[str],
        requirement: DataRequirement
    ) -> tuple:
        """尝试从缓存获取"""
        found = {}
        missing = []

        for code in codes:
            cache_key = self._make_cache_key(code, requirement)
            if cache_key in self._cache:
                # 检查缓存是否过期
                if self._is_cache_valid(cache_key):
                    found[code] = self._cache[cache_key]
                else:
                    missing.append(code)
            else:
                missing.append(code)

        return found, missing

    def _try_source(
        self,
        source: Any,
        codes: List[str],
        requirement: DataRequirement,
        **kwargs
    ) -> tuple:
        """尝试从数据源获取"""
        found = {}
        missing = []

        # 调用数据源的 fetch 方法
        if hasattr(source, 'fetch'):
            try:
                data = source.fetch(
                    codes=codes,
                    fields=requirement.fields,
                    start_date=requirement.start_date,
                    end_date=requirement.end_date,
                    frequency=requirement.frequency,
                    **kwargs
                )
                found.update(data)
                missing = [c for c in codes if c not in found]
            except Exception as e:
                missing = codes
        else:
            missing = codes

        return found, missing

    def _make_cache_key(self, code: str, requirement: DataRequirement) -> str:
        """生成缓存键"""
        fields_str = "_".join(sorted(requirement.fields))
        return f"{code}_{requirement.frequency}_{fields_str}"

    def _cache_data(
        self,
        code: str,
        data: pd.DataFrame,
        requirement: DataRequirement
    ):
        """缓存数据"""
        cache_key = self._make_cache_key(code, requirement)
        self._cache[cache_key] = data
        self._cache_ttl[cache_key] = datetime.now()

    def _is_cache_valid(self, cache_key: str, ttl_minutes: int = 5) -> bool:
        """检查缓存是否有效"""
        if cache_key not in self._cache_ttl:
            return False

        elapsed = (datetime.now() - self._cache_ttl[cache_key]).total_seconds()
        return elapsed < (ttl_minutes * 60)

    def clear_cache(self):
        """清空缓存"""
        self._cache.clear()
        self._cache_ttl.clear()

    def get_cache_stats(self) -> Dict[str, Any]:
        """获取缓存统计"""
        return {
            'cache_size': len(self._cache),
            'cache_keys': list(self._cache.keys())[:10]  # 只显示前10个
        }
