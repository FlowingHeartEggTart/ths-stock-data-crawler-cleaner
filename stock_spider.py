# -*- coding: utf-8 -*-
"""
同花顺股票数据爬虫
爬取网站: http://q.10jqka.com.cn/
"""

import time
import json
import random
import requests
import pandas as pd
from bs4 import BeautifulSoup
import os
from datetime import datetime
import logging

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class StockSpider:
    def __init__(self):
        self.headers = {
            'host': 'q.10jqka.com.cn',
            'Referer': 'http://q.10jqka.com.cn/',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'X-Requested-With': 'XMLHttpRequest'
        }
        self.base_url = 'http://q.10jqka.com.cn/index/index/board/all/field/zdf/order/desc/page/{}/ajax/1/'
        self.data_dir = 'data'
        
        # 确保data目录存在
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
    
    def get_single_page(self, page_id):
        """
        获取单页股票数据
        """
        try:
            url = self.base_url.format(page_id)
            logger.info(f"正在爬取第{page_id}页数据: {url}")
            
            response = requests.get(url, headers=self.headers, timeout=10)
            response.encoding = 'GBK'
            
            if response.status_code != 200:
                logger.error(f"请求失败，状态码: {response.status_code}")
                return []
            
            soup = BeautifulSoup(response.text, 'lxml')
            tr_list = soup.select('tbody tr')
            
            if not tr_list:
                logger.warning(f"第{page_id}页没有找到数据")
                return []
            
            stocks = []
            for each_tr in tr_list:
                try:
                    td_list = each_tr.select('td')
                    if len(td_list) < 14:
                        continue
                    
                    # 获取股票链接
                    link_element = each_tr.select_one('a')
                    stock_link = link_element['href'] if link_element else ''
                    
                    data = {
                        '股票代码': td_list[1].text.strip(),
                        '股票简称': td_list[2].text.strip(),
                        '股票链接': stock_link,
                        '现价': td_list[3].text.strip(),
                        '涨幅': td_list[4].text.strip(),
                        '涨跌': td_list[5].text.strip(),
                        '涨速': td_list[6].text.strip(),
                        '换手': td_list[7].text.strip(),
                        '量比': td_list[8].text.strip(),
                        '振幅': td_list[9].text.strip(),
                        '成交额': td_list[10].text.strip(),
                        '流通股': td_list[11].text.strip(),
                        '流通市值': td_list[12].text.strip(),
                        '市盈率': td_list[13].text.strip(),
                        '爬取时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    }
                    stocks.append(data)
                    
                except Exception as e:
                    logger.error(f"解析股票数据时出错: {e}")
                    continue
            
            logger.info(f"第{page_id}页成功获取{len(stocks)}条数据")
            return stocks
            
        except Exception as e:
            logger.error(f"获取第{page_id}页数据时出错: {e}")
            return []
    
    def get_multiple_pages(self, start_page=1, end_page=5, delay_range=(1, 3)):
        """
        获取多页股票数据
        """
        all_stocks = []
        
        for page_id in range(start_page, end_page + 1):
            stocks = self.get_single_page(page_id)
            all_stocks.extend(stocks)
            
            # 随机延时，避免反爬
            if page_id < end_page:
                delay = random.randint(delay_range[0], delay_range[1])
                logger.info(f"等待{delay}秒后继续...")
                time.sleep(delay)
        
        logger.info(f"总共获取{len(all_stocks)}条股票数据")
        return all_stocks
    
    def save_to_json(self, data, filename=None):
        """
        保存数据到JSON文件
        """
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'stocks_raw_{timestamp}.json'
        
        filepath = os.path.join(self.data_dir, filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            logger.info(f"数据已保存到: {filepath}")
            return filepath
        except Exception as e:
            logger.error(f"保存JSON文件时出错: {e}")
            return None
    
    def save_to_excel(self, data, filename=None):
        """
        保存数据到Excel文件
        """
        if not data:
            logger.warning("没有数据可保存")
            return None
        
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'stocks_raw_{timestamp}.xlsx'
        
        filepath = os.path.join(self.data_dir, filename)
        
        try:
            df = pd.DataFrame(data)
            # 重新排列列的顺序
            columns_order = ['股票代码', '股票简称', '现价', '涨幅', '涨跌', '涨速', 
                           '换手', '量比', '振幅', '成交额', '流通股', '流通市值', 
                           '市盈率', '股票链接', '爬取时间']
            df = df[columns_order]
            
            df.to_excel(filepath, index=False)
            logger.info(f"数据已保存到: {filepath}")
            return filepath
        except Exception as e:
            logger.error(f"保存Excel文件时出错: {e}")
            return None
    
    def crawl_and_save(self, start_page=1, end_page=5, save_format='both'):
        """
        爬取并保存数据
        save_format: 'json', 'excel', 'both'
        """
        logger.info(f"开始爬取股票数据，页面范围: {start_page}-{end_page}")
        
        # 爬取数据
        stocks_data = self.get_multiple_pages(start_page, end_page)
        
        if not stocks_data:
            logger.warning("没有获取到任何数据")
            return None, None
        
        # 保存数据
        json_file = None
        excel_file = None
        
        if save_format in ['json', 'both']:
            json_file = self.save_to_json(stocks_data)
        
        if save_format in ['excel', 'both']:
            excel_file = self.save_to_excel(stocks_data)
        
        return json_file, excel_file


if __name__ == "__main__":
    # 创建爬虫实例
    spider = StockSpider()
    
    # 爬取前5页数据
    json_file, excel_file = spider.crawl_and_save(start_page=1, end_page=273, save_format='both')
    
    if json_file or excel_file:
        print(f"爬取完成！")
        if json_file:
            print(f"JSON文件: {json_file}")
        if excel_file:
            print(f"Excel文件: {excel_file}")
    else:
        print("爬取失败，请检查网络连接或网站是否可访问")