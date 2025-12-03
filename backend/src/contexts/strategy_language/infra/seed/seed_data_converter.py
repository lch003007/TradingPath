"""
seed_data_converter.py - Seed 資料轉換工具
處理 seed 資料中的 datetime 字串轉換
"""

from datetime import datetime
from typing import Dict, Any, List


def convert_seed_data_for_strategies(seed_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    轉換 strategies seed 資料中的 datetime 字串
    
    Args:
        seed_data: 原始 seed 資料列表
        
    Returns:
        轉換後的 seed 資料列表
    """
    converted_data = []
    for data in seed_data:
        converted = data.copy()
        # 轉換 updated_at 字串為 datetime 物件
        if 'updated_at' in converted and isinstance(converted['updated_at'], str):
            try:
                converted['updated_at'] = datetime.fromisoformat(converted['updated_at'].replace('Z', '+00:00'))
            except (ValueError, AttributeError):
                # 如果轉換失敗，嘗試其他格式
                try:
                    converted['updated_at'] = datetime.strptime(converted['updated_at'], '%Y-%m-%dT%H:%M:%S')
                except ValueError:
                    # 如果還是失敗，設為 None（因為欄位是 nullable=True）
                    converted['updated_at'] = None
        converted_data.append(converted)
    return converted_data


