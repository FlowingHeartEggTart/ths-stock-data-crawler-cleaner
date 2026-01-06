# -*- coding: utf-8 -*-
"""
同花顺股票数据采集和清洗主程序
整合爬虫和数据清洗功能，实现完整的数据处理流程
"""

import os
import sys
import argparse
from datetime import datetime
import logging

# 导入自定义模块
from stock_spider import StockSpider
from data_cleaner import StockDataCleaner

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class StockDataProcessor:
    def __init__(self, data_dir='data'):
        self.data_dir = data_dir
        self.spider = StockSpider()
        self.cleaner = StockDataCleaner(data_dir)
        
        # 确保数据目录存在
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)
    
    def run_full_pipeline(self, start_page=1, end_page=5, clean_data=True, remove_outliers=True):
        """
        运行完整的数据处理流程
        1. 爬取原始数据
        2. 数据清洗（可选）
        """
        logger.info("="*50)
        logger.info("开始运行股票数据处理流程")
        logger.info("="*50)
        
        results = {
            'raw_files': [],
            'cleaned_files': [],
            'summary': None,
            'success': False
        }
        
        try:
            # 第一步：爬取数据
            logger.info(f"第一步：爬取股票数据（第{start_page}-{end_page}页）")
            json_file, excel_file = self.spider.crawl_and_save(
                start_page=start_page, 
                end_page=end_page, 
                save_format='both'
            )
            
            if not (json_file or excel_file):
                logger.error("数据爬取失败，终止流程")
                return results
            
            results['raw_files'] = [f for f in [json_file, excel_file] if f]
            logger.info(f"原始数据已保存: {results['raw_files']}")
            
            # 第二步：数据清洗（可选）
            if clean_data:
                logger.info("第二步：数据清洗")
                
                # 使用Excel文件进行清洗（如果存在），否则使用JSON文件
                input_file = excel_file if excel_file else json_file
                
                cleaned_files, summary = self.cleaner.clean_and_process(
                    input_file=input_file,
                    output_format='both',
                    remove_outliers_flag=remove_outliers
                )
                
                if cleaned_files:
                    results['cleaned_files'] = cleaned_files
                    results['summary'] = summary
                    logger.info(f"清洗后数据已保存: {cleaned_files}")
                else:
                    logger.warning("数据清洗失败，但保留原始数据")
            
            results['success'] = True
            logger.info("数据处理流程完成！")
            
        except Exception as e:
            logger.error(f"数据处理流程出错: {e}")
            results['success'] = False
        
        return results
    
    def crawl_only(self, start_page=1, end_page=5):
        """
        仅爬取数据，不进行清洗
        """
        logger.info("仅执行数据爬取...")
        return self.spider.crawl_and_save(start_page, end_page, 'both')
    
    def clean_existing_data(self, file_path=None, remove_outliers=True):
        """
        清洗已存在的数据文件
        """
        if file_path is None:
            # 自动查找最新的原始数据文件
            files = [f for f in os.listdir(self.data_dir) 
                    if f.startswith('stocks_raw_') and f.endswith(('.json', '.xlsx'))]
            if not files:
                logger.error("没有找到原始数据文件")
                return None, None
            
            file_path = os.path.join(self.data_dir, sorted(files)[-1])
        
        logger.info(f"清洗数据文件: {file_path}")
        return self.cleaner.clean_and_process(
            input_file=file_path,
            output_format='both',
            remove_outliers_flag=remove_outliers
        )
    
    def print_results_summary(self, results):
        """
        打印结果摘要
        """
        print("\n" + "="*60)
        print("数据处理结果摘要")
        print("="*60)
        
        if results['success']:
            print("✅ 处理状态: 成功")
            
            if results['raw_files']:
                print(f"\n📄 原始数据文件 ({len(results['raw_files'])}个):")
                for file in results['raw_files']:
                    print(f"   - {os.path.basename(file)}")
            
            if results['cleaned_files']:
                print(f"\n🧹 清洗后数据文件 ({len(results['cleaned_files'])}个):")
                for file in results['cleaned_files']:
                    print(f"   - {os.path.basename(file)}")
            
            if results['summary']:
                print(f"\n📊 数据统计:")
                print(f"   - 总记录数: {results['summary'].get('总记录数', 0)}")
                print(f"   - 股票数量: {results['summary'].get('股票数量', 0)}")
                
                if '涨跌分布' in results['summary']:
                    print(f"   - 涨跌分布: {results['summary']['涨跌分布']}")
                
                if '股票分类分布' in results['summary']:
                    print(f"   - 分类分布: {results['summary']['股票分类分布']}")
        else:
            print("❌ 处理状态: 失败")
        
        print("="*60)


def main():
    """
    主函数，支持命令行参数
    """
    parser = argparse.ArgumentParser(description='同花顺股票数据采集和清洗工具')
    parser.add_argument('--mode', choices=['full', 'crawl', 'clean'], default='full',
                      help='运行模式: full(完整流程), crawl(仅爬取), clean(仅清洗)')
    parser.add_argument('--start-page', type=int, default=1, help='起始页码')
    parser.add_argument('--end-page', type=int, default=5, help='结束页码')
    parser.add_argument('--no-clean', action='store_true', help='跳过数据清洗')
    parser.add_argument('--no-outliers', action='store_true', help='跳过异常值处理')
    parser.add_argument('--input-file', type=str, help='指定要清洗的数据文件路径')
    
    args = parser.parse_args()
    
    # 创建处理器实例
    processor = StockDataProcessor()
    
    if args.mode == 'full':
        # 完整流程
        results = processor.run_full_pipeline(
            start_page=args.start_page,
            end_page=args.end_page,
            clean_data=not args.no_clean,
            remove_outliers=not args.no_outliers
        )
        processor.print_results_summary(results)
        
    elif args.mode == 'crawl':
        # 仅爬取
        json_file, excel_file = processor.crawl_only(args.start_page, args.end_page)
        
        if json_file or excel_file:
            print("✅ 数据爬取成功！")
            if json_file:
                print(f"   JSON文件: {os.path.basename(json_file)}")
            if excel_file:
                print(f"   Excel文件: {os.path.basename(excel_file)}")
        else:
            print("❌ 数据爬取失败")
    
    elif args.mode == 'clean':
        # 仅清洗
        cleaned_files, summary = processor.clean_existing_data(
            file_path=args.input_file,
            remove_outliers=not args.no_outliers
        )
        
        if cleaned_files:
            print("✅ 数据清洗成功！")
            print("清洗后文件:")
            for file in cleaned_files:
                print(f"   - {os.path.basename(file)}")
            
            if summary:
                print(f"\n数据统计:")
                print(f"   总记录数: {summary.get('总记录数', 0)}")
                print(f"   股票数量: {summary.get('股票数量', 0)}")
        else:
            print("❌ 数据清洗失败")


if __name__ == "__main__":
    # 检查依赖
    try:
        import requests
        import pandas as pd
        import numpy as np
        from bs4 import BeautifulSoup
    except ImportError as e:
        print(f"❌ 缺少必要的依赖包: {e}")
        print("请安装必要的包:")
        print("pip install requests pandas numpy beautifulsoup4 lxml openpyxl")
        sys.exit(1)
    
    # 如果没有命令行参数，运行默认的完整流程
    if len(sys.argv) == 1:
        print("🚀 运行默认完整流程（爬取前5页数据并清洗）")
        print("使用 python main.py --help 查看更多选项")
        print()
        
        processor = StockDataProcessor()
        results = processor.run_full_pipeline(start_page=1, end_page=5)
        processor.print_results_summary(results)
    else:
        main()