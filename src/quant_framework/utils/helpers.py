"""
工具函数模块 - 通用辅助函数
"""

import re
from datetime import datetime, timedelta
from typing import List, Tuple, Optional, Dict, Any
import statistics


def normalize_code(code: str) -> str:
    """
    标准化股票代码

    Args:
        code: 原始代码（如 600519, sh600519, 贵州茅台）

    Returns:
        str: 标准化代码（如 600519.SH）
    """
    code = str(code).strip().upper()

    # 移除交易所前缀
    if code.startswith('SH'):
        code = code[2:]
    elif code.startswith('SZ'):
        code = code[2:]
    elif code.startswith('BJ'):
        code = code[2:]

    # 添加交易所后缀
    if '.' not in code:
        if code.startswith('6'):
            code = f"{code}.SH"
        elif code.startswith('0') or code.startswith('3'):
            code = f"{code}.SZ"
        elif code.startswith('8') or code.startswith('4'):
            code = f"{code}.BJ"

    return code


def validate_date_range(
    start_date: str,
    end_date: str,
    format: str = "%Y%m%d"
) -> Tuple[datetime, datetime]:
    """
    验证日期范围

    Args:
        start_date: 开始日期
        end_date: 结束日期
        format: 日期格式

    Returns:
        Tuple[datetime, datetime]: (开始日期, 结束日期)
    """
    try:
        start = datetime.strptime(start_date, format)
        end = datetime.strptime(end_date, format)
    except ValueError:
        raise ValueError(f"日期格式错误，应为 {format}")

    if start > end:
        raise ValueError("开始日期不能晚于结束日期")

    return start, end


def date_to_str(date: datetime, format: str = "%Y%m%d") -> str:
    """日期转字符串"""
    return date.strftime(format)


def str_to_date(date_str: str, format: str = "%Y%m%d") -> datetime:
    """字符串转日期"""
    return datetime.strptime(date_str, format)


def calculate_returns(values: List[float]) -> List[float]:
    """
    计算收益率序列

    Args:
        values: 价值序列

    Returns:
        List[float]: 收益率序列
    """
    if len(values) < 2:
        return []

    returns = []
    for i in range(1, len(values)):
        if values[i - 1] != 0:
            ret = (values[i] - values[i - 1]) / values[i - 1]
            returns.append(ret)
        else:
            returns.append(0)

    return returns


def calculate_max_drawdown(values: List[float]) -> Tuple[float, int, int]:
    """
    计算最大回撤

    Args:
        values: 净值序列

    Returns:
        Tuple[float, int, int]: (最大回撤率, 开始索引, 结束索引)
    """
    if not values:
        return 0.0, 0, 0

    peak = values[0]
    peak_idx = 0
    max_dd = 0.0
    dd_start = 0
    dd_end = 0

    for i, value in enumerate(values):
        if value > peak:
            peak = value
            peak_idx = i

        dd = (peak - value) / peak if peak > 0 else 0
        if dd > max_dd:
            max_dd = dd
            dd_start = peak_idx
            dd_end = i

    return max_dd, dd_start, dd_end


def calculate_sharpe_ratio(
    returns: List[float],
    risk_free_rate: float = 0.03,
    annual_factor: float = 52
) -> float:
    """
    计算夏普比率

    Args:
        returns: 收益率序列
        risk_free_rate: 无风险利率
        annual_factor: 年化因子（周收益=52，日收益=252）

    Returns:
        float: 夏普比率
    """
    if len(returns) < 2:
        return 0.0

    avg_return = statistics.mean(returns) * annual_factor
    std_return = statistics.stdev(returns) * (annual_factor ** 0.5)

    if std_return == 0:
        return 0.0

    return (avg_return - risk_free_rate) / std_return


def format_number(num: float, decimals: int = 2, unit: str = "") -> str:
    """
    格式化数字

    Args:
        num: 数字
        decimals: 小数位数
        unit: 单位后缀

    Returns:
        str: 格式化后的字符串
    """
    if num is None:
        return "N/A"

    if abs(num) >= 1_0000_0000:
        return f"{num / 1_0000_0000:.{decimals}f}亿{unit}"
    elif abs(num) >= 1_0000:
        return f"{num / 1_0000:.{decimals}f}万{unit}"
    else:
        return f"{num:.{decimals}f}{unit}"


def get_trading_days(
    start_date: str,
    end_date: str,
    trading_calendar: Optional[List[str]] = None
) -> List[str]:
    """
    获取交易日列表

    Args:
        start_date: 开始日期
        end_date: 结束日期
        trading_calendar: 交易日历（可选）

    Returns:
        List[str]: 交易日列表
    """
    if trading_calendar:
        return [d for d in trading_calendar if start_date <= d <= end_date]

    # 简单实现：排除周末
    start = str_to_date(start_date)
    end = str_to_date(end_date)

    days = []
    current = start
    while current <= end:
        if current.weekday() < 5:  # 周一到周五
            days.append(date_to_str(current))
        current += timedelta(days=1)

    return days


def align_dataframes(
    dataframes: Dict[str, Any],
    date_column: str = 'date'
) -> Dict[str, Any]:
    """
    对齐多个 DataFrame 的日期索引

    Args:
        dataframes: {code: DataFrame}
        date_column: 日期列名

    Returns:
        Dict[str, DataFrame]: 对齐后的 DataFrame
    """
    import pandas as pd

    # 获取所有日期
    all_dates = set()
    for df in dataframes.values():
        if date_column in df.columns:
            all_dates.update(df[date_column].tolist())

    common_dates = sorted(all_dates)

    # 重新索引
    aligned = {}
    for code, df in dataframes.items():
        if date_column in df.columns:
            df = df.set_index(date_column)
            df = df.reindex(common_dates)
            df = df.reset_index()
            df.rename(columns={'index': date_column}, inplace=True)
        aligned[code] = df

    return aligned


def batch_items(items: List[Any], batch_size: int) -> List[List[Any]]:
    """
    分批处理列表

    Args:
        items: 列表
        batch_size: 批次大小

    Returns:
        List[List[Any]]: 分批后的列表
    """
    return [items[i:i + batch_size] for i in range(0, len(items), batch_size)]
