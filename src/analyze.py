#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hotel Cost Guard - 酒店原材料成本智能管控工具
核心分析模块：OCR 识别 + 价格对比 + 报告生成

版本：v1.0
日期：2026-04-19
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path

# 导入本地模块
from ocr import recognize_invoice
from price_compare import compare_prices, get_market_price
from report_generator import generate_report, generate_feishu_card
from notification import send_feishu_message, send_work_order


def load_config(config_path="config.json"):
    """加载配置文件"""
    if not os.path.exists(config_path):
        print(f"❌ 配置文件不存在：{config_path}")
        print("💡 请先复制配置模板：cp config.example.json config.json")
        sys.exit(1)
    
    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    return config


def analyze_invoice(image_path, config):
    """
    分析进货单
    
    参数:
        image_path: 进货单图片路径
        config: 配置字典
    
    返回:
        analysis_result: 分析结果字典
    """
    print(f"📸 开始识别进货单：{image_path}")
    
    # 1. OCR 识别
    ocr_result = recognize_invoice(image_path)
    if not ocr_result:
        print("❌ OCR 识别失败")
        return None
    
    print(f"✅ OCR 识别成功")
    print(f"   供应商：{ocr_result['supplier']}")
    print(f"   送货日期：{ocr_result['date']}")
    print(f"   商品数量：{len(ocr_result['items'])} 项")
    print(f"   总金额：¥{ocr_result['total']:.2f}")
    
    # 2. 价格对比
    print("\n💰 开始价格对比...")
    price_analysis = compare_prices(ocr_result['items'], config)
    
    # 3. 生成报告
    print("\n📊 生成分析报告...")
    report_data = {
        'ocr_result': ocr_result,
        'price_analysis': price_analysis,
        'hotel_info': config['hotel'],
        'analysis_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    
    report_path = generate_report(report_data, config)
    print(f"✅ 报告已生成：{report_path}")
    
    # 4. 生成飞书卡片
    feishu_card = generate_feishu_card(report_data)
    
    # 5. 派发工单（如有异常）
    abnormal_items = [item for item in price_analysis if item['premium_rate'] > config['thresholds']['yellow_alert']]
    if abnormal_items:
        print(f"\n🔴 发现 {len(abnormal_items)} 项异常商品，正在派发生成工单...")
        send_work_order(abnormal_items, config)
    
    return {
        'success': True,
        'ocr_result': ocr_result,
        'price_analysis': price_analysis,
        'report_path': report_path,
        'feishu_card': feishu_card
    }


def daily_analysis(config):
    """
    每日自动分析任务
    
    参数:
        config: 配置字典
    """
    print("=" * 60)
    print("🤖 Hotel Cost Guard - 每日成本分析")
    print(f"📅 分析日期：{datetime.now().strftime('%Y-%m-%d')}")
    print("=" * 60)
    
    # 获取今日进货单图片
    invoice_dir = Path("data/invoices")
    today = datetime.now().strftime('%Y-%m-%d')
    
    invoice_files = list(invoice_dir.glob(f"*{today}*.jpg")) + \
                   list(invoice_dir.glob(f"*{today}*.png"))
    
    if not invoice_files:
        print(f"⚠️ 未找到今日 ({today}) 的进货单图片")
        return
    
    print(f"📂 发现 {len(invoice_files)} 张进货单")
    
    # 分析每张进货单
    for invoice_path in invoice_files:
        result = analyze_invoice(str(invoice_path), config)
        
        if result and result['success']:
            # 发送飞书通知
            send_feishu_message(result['feishu_card'], config)
            
            # 移动已处理的图片
            processed_dir = invoice_dir / "processed"
            processed_dir.mkdir(exist_ok=True)
            invoice_path.rename(processed_dir / invoice_path.name)
            print(f"✅ 已处理：{invoice_path.name}")
    
    print("\n" + "=" * 60)
    print("✅ 每日分析完成")
    print("=" * 60)


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Hotel Cost Guard - 酒店原材料成本智能管控工具')
    parser.add_argument('--image', type=str, help='进货单图片路径')
    parser.add_argument('--excel', type=str, help='进货单 Excel 文件路径')
    parser.add_argument('--daily', action='store_true', help='执行每日自动分析')
    parser.add_argument('--config', type=str, default='config.json', help='配置文件路径')
    parser.add_argument('--output', type=str, help='输出目录')
    
    args = parser.parse_args()
    
    # 加载配置
    config = load_config(args.config)
    
    # 自定义输出目录
    if args.output:
        config['output_dir'] = args.output
    
    # 执行分析
    if args.image:
        result = analyze_invoice(args.image, config)
        if result and result['success']:
            print("\n✅ 分析完成！")
            print(f"📄 报告路径：{result['report_path']}")
        else:
            print("\n❌ 分析失败")
            sys.exit(1)
    
    elif args.excel:
        # TODO: Excel 解析支持
        print("⚠️ Excel 解析功能开发中，请使用图片格式")
        sys.exit(1)
    
    elif args.daily:
        daily_analysis(config)
    
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == '__main__':
    main()
