# -*- coding: utf-8 -*-
"""
股票数据清洗模块
对爬取的原始股票数据进行清洗和处理
"""

import pandas as pd
import numpy as np
import json
import os
import re
from datetime import datetime
import logging

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class StockDataCleaner:
    def __init__(self, data_dir='data'):
        self.data_dir = data_dir
        
    def load_raw_data(self, file_path):
        """
        加载原始数据
        支持JSON和Excel格式
        """
        try:
            if file_path.endswith('.json'):
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                df = pd.DataFrame(data)
            elif file_path.endswith('.xlsx') or file_path.endswith('.xls'):
                df = pd.read_excel(file_path)
            else:
                raise ValueError("不支持的文件格式，仅支持JSON和Excel")
            
            logger.info(f"成功加载数据，共{len(df)}条记录")
            return df
        except Exception as e:
            logger.error(f"加载数据时出错: {e}")
            return None
    
    def clean_numeric_data(self, df):
        """
        清洗数值型数据
        """
        logger.info("开始清洗数值型数据...")
        
        # 需要清洗的数值型字段
        numeric_fields = {
            '现价': 'current_price',
            '涨幅': 'price_change_pct',
            '涨跌': 'price_change',
            '涨速': 'price_speed',
            '换手': 'turnover_rate',
            '量比': 'volume_ratio',
            '振幅': 'amplitude',
            '成交额': 'turnover',
            '流通股': 'circulating_shares',
            '流通市值': 'market_value',
            '市盈率': 'pe_ratio'
        }
        
        df_clean = df.copy()
        
        for chinese_name, english_name in numeric_fields.items():
            if chinese_name in df_clean.columns:
                original_values = df_clean[chinese_name].copy()
                
                # 清理数据：去除特殊字符，转换为数值
                cleaned_values = self._clean_numeric_column(original_values, chinese_name)
                
                # 添加英文列名
                df_clean[english_name] = cleaned_values
                
                # 记录清洗结果
                valid_count = cleaned_values.notna().sum()
                logger.info(f"{chinese_name} -> {english_name}: {valid_count}/{len(cleaned_values)} 条有效数据")
        
        return df_clean
    
    def _clean_numeric_column(self, series, column_name):
        """
        清洗单个数值列
        """
        def clean_value(value):
            if pd.isna(value) or value == '' or value == '--':
                return np.nan
            
            # 转换为字符串
            str_value = str(value).strip()
            
            # 处理百分比
            if '%' in str_value:
                try:
                    return float(str_value.replace('%', '')) / 100
                except:
                    return np.nan
            
            # 处理带单位的数值（万、亿等）
            if '万' in str_value:
                try:
                    num = float(re.findall(r'[-+]?\d*\.?\d+', str_value)[0])
                    return num * 10000
                except:
                    return np.nan
            elif '亿' in str_value:
                try:
                    num = float(re.findall(r'[-+]?\d*\.?\d+', str_value)[0])
                    return num * 100000000
                except:
                    return np.nan
            
            # 处理普通数值
            try:
                # 去除所有非数字和小数点、负号的字符
                cleaned = re.sub(r'[^\d\.\-\+]', '', str_value)
                if cleaned:
                    return float(cleaned)
                else:
                    return np.nan
            except:
                return np.nan
        
        return series.apply(clean_value)
    
    def clean_text_data(self, df):
        """
        清洗文本数据
        """
        logger.info("开始清洗文本数据...")
        
        df_clean = df.copy()
        
        # 清洗股票代码
        if '股票代码' in df_clean.columns:
            df_clean['stock_code'] = df_clean['股票代码'].astype(str).str.strip()
            df_clean['stock_code'] = df_clean['stock_code'].str.replace(r'[^\d]', '', regex=True)
        
        # 清洗股票简称
        if '股票简称' in df_clean.columns:
            df_clean['stock_name'] = df_clean['股票简称'].astype(str).str.strip()
        
        # 清洗股票链接
        if '股票链接' in df_clean.columns:
            df_clean['stock_url'] = df_clean['股票链接'].astype(str).str.strip()
            # 补全链接
            base_url = "http://q.10jqka.com.cn"
            df_clean['stock_url'] = df_clean['stock_url'].apply(
                lambda x: base_url + x if x and not x.startswith('http') else x
            )
        
        return df_clean
    
    def add_derived_features(self, df):
        """
        添加衍生特征
        """
        logger.info("添加衍生特征...")
        
        df_enhanced = df.copy()
        
        # 添加股票分类（基于股票代码）
        if 'stock_code' in df_enhanced.columns:
            def get_stock_category(code):
                if pd.isna(code) or code == '':
                    return '未知'
                code_str = str(code)
                if code_str.startswith('60'):
                    return '沪市主板'
                elif code_str.startswith('00'):
                    return '深市主板'
                elif code_str.startswith('30'):
                    return '创业板'
                elif code_str.startswith('68'):
                    return '科创板'
                else:
                    return '其他'
            
            df_enhanced['stock_category'] = df_enhanced['stock_code'].apply(get_stock_category)
        
        # 添加涨跌状态
        if 'price_change_pct' in df_enhanced.columns:
            def get_price_status(change_pct):
                if pd.isna(change_pct):
                    return '未知'
                elif change_pct > 0:
                    return '上涨'
                elif change_pct < 0:
                    return '下跌'
                else:
                    return '平盘'
            
            df_enhanced['price_status'] = df_enhanced['price_change_pct'].apply(get_price_status)
        
        # 添加成交额等级
        if 'turnover' in df_enhanced.columns:
            df_enhanced['turnover_level'] = pd.cut(
                df_enhanced['turnover'], 
                bins=[0, 10000000, 50000000, 100000000, 500000000, float('inf')],
                labels=['极低', '低', '中', '高', '极高'],
                include_lowest=True
            )
        
        return df_enhanced
    
    def remove_outliers(self, df, columns=None, method='iqr', threshold=1.5):
        """
        去除异常值
        method: 'iqr'(四分位距法) 或 'zscore'(Z-score法)
        """
        logger.info(f"使用{method}方法去除异常值...")
        
        df_clean = df.copy()
        
        if columns is None:
            # 默认对数值型列进行异常值检测
            numeric_columns = df_clean.select_dtypes(include=[np.number]).columns
            columns = [col for col in numeric_columns if 'price_change_pct' not in col]  # 涨幅可能有极值，不去除
        
        original_count = len(df_clean)
        
        for column in columns:
            if column not in df_clean.columns:
                continue
                
            if method == 'iqr':
                Q1 = df_clean[column].quantile(0.25)
                Q3 = df_clean[column].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - threshold * IQR
                upper_bound = Q3 + threshold * IQR
                
                outliers = (df_clean[column] < lower_bound) | (df_clean[column] > upper_bound)
                df_clean = df_clean[~outliers]
                
            elif method == 'zscore':
                z_scores = np.abs((df_clean[column] - df_clean[column].mean()) / df_clean[column].std())
                outliers = z_scores > threshold
                df_clean = df_clean[~outliers]
        
        removed_count = original_count - len(df_clean)
        logger.info(f"去除{removed_count}条异常数据，剩余{len(df_clean)}条")
        
        return df_clean
    
    def generate_summary_stats(self, df):
        """
        生成数据汇总统计信息
        """
        logger.info("生成汇总统计信息...")
        
        summary = {}
        
        # 基本信息
        summary['总记录数'] = len(df)
        summary['股票数量'] = df['stock_code'].nunique() if 'stock_code' in df.columns else 0
        
        # 数值型字段统计
        numeric_columns = df.select_dtypes(include=[np.number]).columns
        if len(numeric_columns) > 0:
            summary['数值统计'] = df[numeric_columns].describe().to_dict()
        
        # 分类统计
        if 'stock_category' in df.columns:
            summary['股票分类分布'] = df['stock_category'].value_counts().to_dict()
        
        if 'price_status' in df.columns:
            summary['涨跌分布'] = df['price_status'].value_counts().to_dict()
        
        return summary
    
    def clean_and_process(self, input_file, output_format='both', remove_outliers_flag=True):
        """
        完整的数据清洗和处理流程
        """
        logger.info(f"开始处理文件: {input_file}")
        
        # 1. 加载原始数据
        df_raw = self.load_raw_data(input_file)
        if df_raw is None:
            return None, None
        
        # 2. 清洗数值型数据
        df_numeric_clean = self.clean_numeric_data(df_raw)
        
        # 3. 清洗文本数据
        df_text_clean = self.clean_text_data(df_numeric_clean)
        
        # 4. 添加衍生特征
        df_enhanced = self.add_derived_features(df_text_clean)
        
        # 5. 去除异常值（可选）
        if remove_outliers_flag:
            df_final = self.remove_outliers(df_enhanced)
        else:
            df_final = df_enhanced
        
        # 6. 生成汇总统计
        summary_stats = self.generate_summary_stats(df_final)
        
        # 7. 保存清洗后的数据
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        saved_files = []
        
        if output_format in ['excel', 'both']:
            excel_file = os.path.join(self.data_dir, f'stocks_cleaned_{timestamp}.xlsx')
            df_final.to_excel(excel_file, index=False)
            saved_files.append(excel_file)
            logger.info(f"清洗后数据已保存到: {excel_file}")
        
        if output_format in ['json', 'both']:
            json_file = os.path.join(self.data_dir, f'stocks_cleaned_{timestamp}.json')
            df_final.to_json(json_file, orient='records', force_ascii=False, indent=2)
            saved_files.append(json_file)
            logger.info(f"清洗后数据已保存到: {json_file}")
        
        # 保存汇总统计信息
        summary_file = os.path.join(self.data_dir, f'data_summary_{timestamp}.json')
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary_stats, f, ensure_ascii=False, indent=2, default=str)
        saved_files.append(summary_file)
        logger.info(f"数据汇总已保存到: {summary_file}")
        
        logger.info(f"数据清洗完成！原始数据: {len(df_raw)}条, 清洗后: {len(df_final)}条")
        
        return saved_files, summary_stats


if __name__ == "__main__":
    # 创建数据清洗实例
    cleaner = StockDataCleaner()
    
    # 查找最新的原始数据文件
    data_dir = 'data'
    if os.path.exists(data_dir):
        files = [f for f in os.listdir(data_dir) if f.startswith('stocks_raw_') and f.endswith(('.json', '.xlsx'))]
        if files:
            # 选择最新的文件
            latest_file = sorted(files)[-1]
            input_file = os.path.join(data_dir, latest_file)
            
            print(f"正在处理文件: {input_file}")
            
            # 执行清洗
            saved_files, summary = cleaner.clean_and_process(input_file, output_format='both')
            
            if saved_files:
                print("数据清洗完成！生成的文件:")
                for file in saved_files:
                    print(f"  - {file}")
                
                # 打印汇总信息
                print(f"\n数据汇总:")
                print(f"  总记录数: {summary.get('总记录数', 0)}")
                print(f"  股票数量: {summary.get('股票数量', 0)}")
                if '涨跌分布' in summary:
                    print(f"  涨跌分布: {summary['涨跌分布']}")
            else:
                print("数据清洗失败")
        else:
            print("没有找到原始数据文件，请先运行爬虫程序")
    else:
        print("数据目录不存在，请先运行爬虫程序")