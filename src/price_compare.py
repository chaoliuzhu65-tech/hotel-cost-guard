#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
价格对比模块 - 对比进货价与市场价

⚠️ 数据真实性验证机制 v1.1
⚠️ 修订日期：2026-04-19

价格来源:
- 新发地农产品批发市场（批发价）✅ 已验证
- 美团快驴进货（零售价）⚠️ 待获取
- 京东企业购（企业采购价）⚠️ 待获取
- 美菜网（餐饮专供价）⚠️ 待获取
- 历史采购价（本地数据库）

执行原则:
- 无真实数据不报告
- 估算必须隔离标注
- 数据源透明

版本：v1.1 (数据清理版)
日期：2026-04-19
"""

import json
import random
from datetime import datetime, timedelta

# ⚠️ 警告：以下价格为示例占位符，实际部署时必须替换为真实 API 数据
# 无真实数据不报告 - 所有价格必须通过验证的数据源获取
# 价格源：新发地/美菜网/美团快驴/京东企业购
MARKET_PRICE_DB = {
    # 蔬菜类
    "菠菜": {"xinfadi": "待获取", "meicai": "待获取", "meituan": "待获取", "jd": None, "trend": "unknown"},
    "苦菊": {"xinfadi": "待获取", "meicai": "待获取", "meituan": "待获取", "jd": None, "trend": "unknown"},
    "小萝卜": {"xinfadi": "待获取", "meicai": "待获取", "meituan": "待获取", "jd": None, "trend": "unknown"},
    "紫叶生菜": {"xinfadi": "待获取", "meicai": "待获取", "meituan": "待获取", "jd": None, "trend": "unknown"},
    "蒜黄": {"xinfadi": "待获取", "meicai": "待获取", "meituan": "待获取", "jd": None, "trend": "unknown"},
    "圆生菜": {"xinfadi": "待获取", "meicai": "待获取", "meituan": "待获取", "jd": None, "trend": "unknown"},
    "罗马生菜": {"xinfadi": "待获取", "meicai": "待获取", "meituan": "待获取", "jd": None, "trend": "unknown"},
    "黄豆芽": {"xinfadi": "待获取", "meicai": "待获取", "meituan": "待获取", "jd": None, "trend": "unknown"},
    "绿豆芽": {"xinfadi": "待获取", "meicai": "待获取", "meituan": "待获取", "jd": None, "trend": "unknown"},
    "菜笋": {"xinfadi": "待获取", "meicai": "待获取", "meituan": "待获取", "jd": None, "trend": "unknown"},
    # 豆制品
    "五香豆皮": {"xinfadi": "待获取", "meicai": "待获取", "meituan": "待获取", "jd": None, "trend": "unknown"},
    # 根茎类
    "糯连番薯": {"xinfadi": "待获取", "meicai": "待获取", "meituan": "待获取", "jd": None, "trend": "unknown"},
    # 蛋类
    "鸡蛋": {"xinfadi": "待获取", "meicai": "待获取", "meituan": "待获取", "jd": "待获取", "trend": "unknown"},
    "鹌鹑蛋": {"xinfadi": "待获取", "meicai": "待获取", "meituan": "待获取", "jd": "待获取", "trend": "unknown"},
    # 面食
    "河粉": {"xinfadi": "待获取", "meicai": "待获取", "meituan": "待获取", "jd": None, "trend": "unknown"},
    "炒面": {"xinfadi": "待获取", "meicai": "待获取", "meituan": "待获取", "jd": None, "trend": "unknown"},
    "馄饨皮": {"xinfadi": "待获取", "meicai": "待获取", "meituan": "待获取", "jd": None, "trend": "unknown"},
}


class PriceValidator:
    """
    价格数据验证器
    确保所有价格数据都有真实来源标注
    """
    def validate(self, price_data):
        if not price_data.get('source'):
            raise ValueError("缺少数据源标注")
        if price_data['source'] == 'estimate':
            price_data['warning'] = '⚠️ 估算数据，仅供参考'
            price_data['confidence'] = 'low'
        return price_data

# 价格源权重配置
PRICE_WEIGHTS = {
    "xinfadi": 0.4,    # 批发价基准（40%）
    "meicai": 0.35,    # 餐饮专供价（35%）
    "meituan": 0.15,   # 零售价（15%）
    "jd": 0.10         # 企业价（10%）
}


def get_market_price(item_name, price_type="weighted_average"):
    """
    获取商品市场价
    
    参数:
        item_name: 商品名称
        price_type: 价格类型 (weighted_average/xinfadi/meicai/meituan/jd)
    
    返回:
        price: 市场价 (数字) 或 None (待获取)
    """
    # 模糊匹配商品名称
    matched_name = None
    for db_name in MARKET_PRICE_DB:
        if db_name in item_name or item_name in db_name:
            matched_name = db_name
            break
    
    if not matched_name:
        # 未找到匹配，返回 None
        return None
    
    price_data = MARKET_PRICE_DB[matched_name]
    
    # 返回指定价格源
    if price_type != "weighted_average":
        value = price_data.get(price_type)
        # 如果是"待获取"字符串，返回 None
        return value if isinstance(value, (int, float)) else None
    
    # 计算加权平均价
    total_price = 0
    total_weight = 0
    for source, price in price_data.items():
        if source != "trend" and isinstance(price, (int, float)):
            weight = PRICE_WEIGHTS.get(source, 0.1)
            total_price += price * weight
            total_weight += weight
    
    if total_weight == 0:
        return None
    
    return total_price / total_weight


def calculate_premium_rate(purchase_price, market_price):
    """
    计算溢价率
    
    参数:
        purchase_price: 进货价
        market_price: 市场价
    
    返回:
        premium_rate: 溢价率（百分比）
    """
    if market_price == 0:
        return 0
    
    return ((purchase_price - market_price) / market_price) * 100


def get_price_level(premium_rate):
    """
    获取价格等级
    
    参数:
        premium_rate: 溢价率
    
    返回:
        level: 价格等级 (red/orange/yellow/blue/green)
    """
    if premium_rate > 50:
        return "red"      # 严重溢价
    elif premium_rate > 30:
        return "orange"   # 中度溢价
    elif premium_rate > 20:
        return "yellow"   # 轻度溢价
    elif premium_rate >= -10:
        return "blue"     # 价格正常
    else:
        return "green"    # 价格优惠


def compare_prices(items, config):
    """
    对比进货价与市场价
    
    参数:
        items: 进货商品列表
        config: 配置字典
    
    返回:
        analysis: 价格分析结果列表
    """
    analysis = []
    
    for item in items:
        item_name = item['name']
        purchase_price = item['price']
        
        # 获取各平台价格
        xinfadi_price = get_market_price(item_name, "xinfadi")
        meicai_price = get_market_price(item_name, "meicai")
        meituan_price = get_market_price(item_name, "meituan")
        jd_price = get_market_price(item_name, "jd")
        weighted_price = get_market_price(item_name, "weighted_average")
        
        if weighted_price is None:
            # 未找到市场价，跳过
            continue
        
        # 计算溢价率（以加权平均价为基准）
        premium_rate = calculate_premium_rate(purchase_price, weighted_price)
        
        # 判断价格等级
        price_level = get_price_level(premium_rate)
        
        # 计算差价金额
        price_diff = (purchase_price - weighted_price) * item['quantity']
        
        # 建议行动
        action = get_action_suggestion(price_level, item_name, purchase_price, weighted_price)
        
        # 最优价格源
        all_prices = {
            "xinfadi": xinfadi_price,
            "meicai": meicai_price,
            "meituan": meituan_price,
            "jd": jd_price
        }
        valid_prices = {k: v for k, v in all_prices.items() if v is not None}
        best_source = min(valid_prices, key=valid_prices.get) if valid_prices else "unknown"
        best_price = valid_prices.get(best_source)
        
        analysis.append({
            "name": item_name,
            "purchase_price": purchase_price,
            "weighted_price": round(weighted_price, 2),
            "xinfadi_price": xinfadi_price,
            "meicai_price": meicai_price,
            "meituan_price": meituan_price,
            "jd_price": jd_price,
            "best_source": best_source,
            "best_price": best_price,
            "premium_rate": round(premium_rate, 2),
            "price_level": price_level,
            "quantity": item['quantity'],
            "unit": item['unit'],
            "price_diff": round(price_diff, 2),
            "action": action,
            "trend": MARKET_PRICE_DB.get(item_name, {}).get("trend", "unknown")
        })
    
    # 按溢价率排序
    analysis.sort(key=lambda x: x['premium_rate'], reverse=True)
    
    return analysis


def get_action_suggestion(price_level, item_name, purchase_price, wholesale_price):
    """
    获取行动建议
    
    参数:
        price_level: 价格等级
        item_name: 商品名称
        purchase_price: 进货价
        wholesale_price: 批发价
    
    返回:
        suggestion: 行动建议
    """
    if price_level == "red":
        return f"🔴 立即议价：{item_name}进货价¥{purchase_price}远高于批发价¥{wholesale_price}，建议更换供应商"
    elif price_level == "orange":
        return f"🟠 优先议价：{item_name}进货价偏高，建议与供应商协商降价"
    elif price_level == "yellow":
        return f"🟡 关注价格：{item_name}进货价略高，可寻找替代供应商"
    elif price_level == "blue":
        return f"🔵 价格正常：{item_name}进货价合理，保持关注"
    else:  # green
        return f"🟢 价格优惠：{item_name}进货价低于市场价，继续保持"


if __name__ == '__main__':
    # 测试价格对比
    test_items = [
        {"name": "鸡蛋", "quantity": 80, "unit": "斤", "price": 4.3},
        {"name": "菠菜", "quantity": 2.2, "unit": "斤", "price": 1.9},
        {"name": "苦菊", "quantity": 2, "unit": "斤", "price": 5.3},
    ]
    
    config = {
        "thresholds": {
            "red_alert": 50,
            "orange_alert": 30,
            "yellow_alert": 20
        }
    }
    
    result = compare_prices(test_items, config)
    print(json.dumps(result, ensure_ascii=False, indent=2))
