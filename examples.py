# -*- coding: utf-8 -*-
"""
使用示例脚本
演示如何使用股票数据爬虫和清洗系统
"""

from stock_spider import StockSpider
from data_cleaner import StockDataCleaner
from main import StockDataProcessor
import pandas as pd

def example_1_basic_crawling():
    """
    示例1: 基础爬虫使用
    """
    print("="*50)
    print("示例1: 基础爬虫使用")
    print("="*50)
    
    # 创建爬虫实例
    spider = StockSpider()
    
    # 爬取前3页数据
    json_file, excel_file = spider.crawl_and_save(start_page=1, end_page=3)
    
    if excel_file:
        # 读取并显示部分数据
        df = pd.read_excel(excel_file)
        print(f"成功爬取 {len(df)} 条股票数据")
        print("前5条数据预览:")
        print(df[['股票代码', '股票简称', '现价', '涨幅', '成交额']].head())
        return excel_file
    else:
        print("爬取失败")
        return None

def example_2_data_cleaning():
    """
    示例2: 数据清洗使用
    """
    print("\n" + "="*50)
    print("示例2: 数据清洗使用")
    print("="*50)
    
    # 首先爬取一些数据
    spider = StockSpider()
    json_file, excel_file = spider.crawl_and_save(start_page=1, end_page=2)
    
    if not excel_file:
        print("没有数据可清洗")
        return
    
    # 创建清洗器实例
    cleaner = StockDataCleaner()
    
    # 清洗数据
    cleaned_files, summary = cleaner.clean_and_process(
        input_file=excel_file,
        output_format='both',
        remove_outliers_flag=True
    )
    
    if cleaned_files:
        print(f"数据清洗完成，生成文件: {len(cleaned_files)} 个")
        
        # 显示统计信息
        if summary:
            print(f"原始记录: 约40条 -> 清洗后: {summary.get('总记录数', 0)}条")
            print(f"涨跌分布: {summary.get('涨跌分布', {})}")
            print(f"股票分类: {summary.get('股票分类分布', {})}")

def example_3_full_pipeline():
    """
    示例3: 完整数据处理流程
    """
    print("\n" + "="*50)
    print("示例3: 完整数据处理流程")
    print("="*50)
    
    # 创建处理器实例
    processor = StockDataProcessor()
    
    # 运行完整流程
    results = processor.run_full_pipeline(
        start_page=1, 
        end_page=2,  # 爬取前2页
        clean_data=True,
        remove_outliers=True
    )
    
    # 显示结果
    processor.print_results_summary(results)

def example_4_custom_analysis():
    """
    示例4: 自定义数据分析
    """
    print("\n" + "="*50)
    print("示例4: 自定义数据分析")
    print("="*50)
    
    # 爬取数据
    spider = StockSpider()
    json_file, excel_file = spider.crawl_and_save(start_page=1, end_page=3)
    
    if not excel_file:
        print("没有数据可分析")
        return
    
    # 读取数据
    df = pd.read_excel(excel_file)
    print(f"分析数据集: {len(df)} 条记录")
    
    # 清洗数值列（简化版）
    df['涨幅_数值'] = df['涨幅'].str.replace('%', '').astype(float)
    df['换手_数值'] = df['换手'].str.replace('%', '').astype(float)
    
    # 基础统计分析
    print("\n涨幅统计:")
    print(f"  平均涨幅: {df['涨幅_数值'].mean():.2f}%")
    print(f"  最大涨幅: {df['涨幅_数值'].max():.2f}%")
    print(f"  最小涨幅: {df['涨幅_数值'].min():.2f}%")
    
    print("\n换手率统计:")
    print(f"  平均换手率: {df['换手_数值'].mean():.2f}%")
    print(f"  高换手率股票(>5%): {len(df[df['换手_数值'] > 5])} 只")
    
    # 找出涨幅最大的股票
    top_gainer = df.loc[df['涨幅_数值'].idxmax()]
    print(f"\n涨幅最大股票: {top_gainer['股票简称']} ({top_gainer['股票代码']}) - {top_gainer['涨幅']}")

if __name__ == "__main__":
    print("同花顺股票数据爬虫系统 - 使用示例")
    print("请选择要运行的示例:")
    print("1. 基础爬虫使用")
    print("2. 数据清洗使用") 
    print("3. 完整数据处理流程")
    print("4. 自定义数据分析")
    print("5. 运行所有示例")
    
    try:
        choice = input("\n请输入选择(1-5): ").strip()
        
        if choice == '1':
            example_1_basic_crawling()
        elif choice == '2':
            example_2_data_cleaning()
        elif choice == '3':
            example_3_full_pipeline()
        elif choice == '4':
            example_4_custom_analysis()
        elif choice == '5':
            example_1_basic_crawling()
            example_2_data_cleaning()
            example_3_full_pipeline()
            example_4_custom_analysis()
        else:
            print("无效选择，运行默认示例...")
            example_3_full_pipeline()
            
    except KeyboardInterrupt:
        print("\n\n程序被用户中断")
    except Exception as e:
        print(f"\n运行出错: {e}")
        print("请检查网络连接和依赖包安装")
    
    print("\n示例运行完成！")