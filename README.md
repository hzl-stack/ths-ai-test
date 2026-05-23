# AI舆情分析日报系统 (Daily AI Insight Engine)

## 项目概述

本系统是一个用于从每日AI行业新闻中提取结构化洞察，并生成可读分析报告与可视化结果的自动化系统。

## 系统架构

```
数据源 → 爬虫层 → 清洗层 → 数据转化层 → 应用输出层
                                    ↓
                            [日报文件 + 可视化HTML]
```

### 四层架构

| 层级 | 功能 | 技术方案 |
|------|------|----------|
| 爬虫层 | 原始数据获取 | Python httpx + BeautifulSoup / RSS解析 |
| 清洗层 | 过滤无效信息 | 正则过滤 + 去重处理 |
| 数据转化层 | 结构化Schema设计 | Pydantic模型定义 |
| 应用输出层 | 报告生成+可视化 | Jinja2模板 + ECharts |

## 数据源

### 已配置的数据源

| 数据源 | 类型 | 说明 |
|--------|------|------|
| 量子位 | 科技媒体 | AI行业深度报道 |
| arXiv cs.AI/CL/LG | 学术渠道 | 前沿学术论文 |
| Hacker News | 聚合平台 | 技术社区热点 |
| TechCrunch AI | 聚合平台 | 国际科技新闻 |

## 项目结构

```
ai-test/
├── config/
│   ├── config.py          # 配置管理模块
│   └── config.yaml        # 配置文件
├── source-data/           # 原始抓取数据
│   └── raw/               # 原始响应数据
├── data/
│   └── processed/         # 清洗后数据
├── src/
│   ├── schema.py          # 数据模型定义
│   ├── utils.py           # 工具函数
│   ├── crawler.py         # 爬虫模块
│   ├── cleaner.py         # 数据清洗模块
│   ├── analyzer.py        # AI分析模块
│   └── reporter.py        # 日报生成模块
├── templates/
│   └── report_template.html  # 日报HTML模板
├── scripts/
│   └── generate_mock_data.py # 模拟数据生成
├── output/                # 输出文件
├── logs/                  # 日志文件
├── .env                   # 环境变量配置
├── main.py                # 主入口
└── requirements.txt       # 依赖列表
```

## 安装

```bash
# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑.env文件，填入GLM API Key
```

## 使用方法

```bash
# 执行完整流程
python main.py --all

# 分步执行
python main.py --crawl    # 数据抓取
python main.py --clean    # 数据清洗
python main.py --analyze  # AI分析
python main.py --report   # 生成日报
```

## 环境变量配置

在`.env`文件中配置：

```env
# AI模型配置
AI_MODEL=glm-5.1
GLM_API_KEY=your_api_key_here
GLM_API_BASE_URL=https://open.bigmodel.cn/api/paas/v4
```

## 数据Schema

### NewsItem (原始数据)

| 字段 | 类型 | 说明 |
|------|------|------|
| title | str | 新闻标题 |
| content | str | 正文内容或摘要 |
| source | str | 来源媒体名称 |
| source_type | SourceType | 来源类型 |
| url | str | 原文链接 |
| published_at | datetime | 发布时间 |
| extracted_at | datetime | 抓取时间 |

### ProcessedNews (分析后数据)

| 字段 | 类型 | 说明 |
|------|------|------|
| original | NewsItem | 原始数据 |
| summary | str | AI生成的短摘要 |
| keywords | List[str] | 提取的关键词 |
| category | Category | 分类 |
| sentiment | Sentiment | 情感倾向 |
| importance | int | 重要程度1-5 |
| related_companies | List[str] | 相关公司 |
| related_products | List[str] | 相关产品 |

## 输出示例

生成的日报包含：

- 今日热点事件（Top 5）
- 分类统计（饼图）
- 情感分布（柱状图）
- 热点关键词（词云）
- 重要程度分布

## 技术栈

- **语言**: Python 3.10+
- **HTTP客户端**: httpx
- **HTML解析**: BeautifulSoup4
- **数据验证**: Pydantic v2
- **AI模型**: GLM-5.1
- **模板引擎**: Jinja2
- **可视化**: ECharts

## License

MIT
