# 同花顺股票数据爬虫与清洗系统

## 项目简介

本项目实现了对同花顺股票网站(http://q.10jqka.com.cn/)的数据爬取和清洗功能，主要包括：

1. **股票数据爬虫** - 爬取同花顺网站的股票行情数据
2. **数据清洗模块** - 对原始数据进行清洗和处理
3. **完整数据处理流程** - 整合爬虫和清洗功能

## 网页分析

### 网页特点
- **Ajax动态网页**: 翻页时URL不变，通过Ajax请求获取数据
- **请求方式**: GET请求，需要特定的请求头
- **数据格式**: 响应为HTML格式，需要解析获取结构化数据

### 关键技术点
- 模拟浏览器请求头，包含`host`, `Referer`, `User-Agent`, `X-Requested-With`
- 处理GBK编码
- 解析HTML获取表格数据
- 反爬虫策略：随机延时

## 项目结构

```
d:\study\Big_Data_Practice\work\
├── data/                          # 数据存储目录
│   ├── stocks_raw_*.json         # 原始数据(JSON格式)
│   ├── stocks_raw_*.xlsx         # 原始数据(Excel格式)
│   ├── stocks_cleaned_*.json     # 清洗后数据(JSON格式)
│   ├── stocks_cleaned_*.xlsx     # 清洗后数据(Excel格式)
│   └── data_summary_*.json       # 数据统计摘要
├── stock_spider.py               # 股票数据爬虫
├── data_cleaner.py               # 数据清洗模块
├── main.py                       # 主程序
├── requirements.txt              # 依赖包列表
└── README.md                     # 说明文档
```

## 安装依赖

```bash
pip install -r requirements.txt
```

或手动安装：
```bash
pip install requests pandas numpy beautifulsoup4 lxml openpyxl
```

## 使用方法

### 1. 运行完整流程（推荐）

```bash
# 默认爬取前5页数据并进行清洗
python main.py
```

### 2. 命令行参数使用

```bash
# 查看帮助
python main.py --help

# 爬取指定页面范围
python main.py --start-page 1 --end-page 10

# 仅爬取数据，不清洗
python main.py --mode crawl --start-page 1 --end-page 3

# 仅清洗已有数据
python main.py --mode clean

# 跳过异常值处理
python main.py --no-outliers

# 跳过数据清洗
python main.py --no-clean
```

### 3. 单独使用各模块

#### 仅使用爬虫
```python
from stock_spider import StockSpider

spider = StockSpider()
json_file, excel_file = spider.crawl_and_save(start_page=1, end_page=5)
```

#### 仅使用数据清洗
```python
from data_cleaner import StockDataCleaner

cleaner = StockDataCleaner()
cleaned_files, summary = cleaner.clean_and_process('data/stocks_raw_xxx.xlsx')
```

## 功能特点

### 爬虫功能
- ✅ Ajax动态网页数据获取
- ✅ 多页数据批量爬取
- ✅ 反爬虫策略（随机延时）
- ✅ 异常处理和重试机制
- ✅ 支持JSON和Excel格式保存
- ✅ 详细的日志记录

### 数据清洗功能
- ✅ 数值型数据清洗（百分比、单位转换等）
- ✅ 文本数据标准化
- ✅ 异常值检测和处理
- ✅ 衍生特征生成（股票分类、涨跌状态等）
- ✅ 数据统计和摘要生成
- ✅ 支持多种输出格式

### 数据字段

#### 原始字段
- 股票代码、股票简称、股票链接
- 现价、涨幅、涨跌、涨速
- 换手、量比、振幅
- 成交额、流通股、流通市值、市盈率

#### 清洗后新增字段
- 英文字段名（如`current_price`, `price_change_pct`等）
- 股票分类（沪市主板、深市主板、创业板、科创板）
- 涨跌状态（上涨、下跌、平盘）
- 成交额等级（极低、低、中、高、极高）

## 数据示例

### 原始数据格式
```json
{
  "股票代码": "000001",
  "股票简称": "平安银行",
  "现价": "10.50",
  "涨幅": "2.50%",
  "成交额": "12.5万",
  ...
}
```

### 清洗后数据格式
```json
{
  "股票代码": "000001",
  "stock_code": "000001",
  "股票简称": "平安银行", 
  "stock_name": "平安银行",
  "current_price": 10.50,
  "price_change_pct": 0.025,
  "turnover": 125000,
  "stock_category": "深市主板",
  "price_status": "上涨",
  ...
}
```

## 注意事项

1. **网络连接**: 确保网络连接正常，能够访问同花顺网站
2. **反爬虫**: 程序内置了随机延时机制，建议不要频繁大量爬取
3. **数据时效**: 股票数据实时变化，爬取的数据反映爬取时的状态
4. **合规使用**: 请遵守网站的robots.txt协议和相关法律法规

## 错误处理

程序具有完善的错误处理机制：
- 网络请求失败自动记录日志
- 数据解析异常跳过当前记录
- 文件保存失败提供错误信息
- 支持部分数据成功处理

## 扩展功能

### 可扩展的功能点
1. 添加更多数据源
2. 实现增量数据更新
3. 添加数据可视化功能
4. 实现数据库存储
5. 添加数据分析报告生成

### 自定义配置
可以通过修改类的初始化参数来自定义：
- 爬取的字段
- 清洗规则
- 输出格式
- 存储路径

## 常见问题

**Q: 爬取失败怎么办？**
A: 检查网络连接，确认目标网站可访问，查看日志了解具体错误原因

**Q: 数据清洗结果不符合预期？**
A: 可以查看生成的汇总统计文件，了解数据分布情况，调整清洗参数

**Q: 如何处理大量数据？**
A: 可以分批次爬取，使用更大的延时间隔，避免对服务器造成压力

## 许可证

本项目仅供学习和研究使用，请遵守相关法律法规和网站使用条款。