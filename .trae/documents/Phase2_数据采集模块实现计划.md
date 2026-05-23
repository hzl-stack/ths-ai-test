# Phase 2: 数据采集模块实现计划

## 一、计划概述

根据用户选择的**方案A（综合平衡型）**，本阶段将实现数据采集模块，包含以下数据源：
- 机器之心（中文科技媒体）
- 量子位（中文科技媒体）
- arXiv cs.AI（学术渠道）
- Hacker News（聚合平台）
- TechCrunch AI（聚合平台）

## 二、文件修改计划

### 2.1 更新配置文件

**文件**: `/usr/local/code/ths/ai-test/config/config.yaml`

**修改内容**:
- 添加5个数据源配置
- 启用方案A中的数据源

### 2.2 创建爬虫模块

**文件**: `/usr/local/code/ths/ai-test/src/crawler.py`

**功能**:
- RSS订阅解析
- Hacker News API调用
- arXiv RSS解析
- 数据格式化与存储

### 2.3 创建工具函数

**文件**: `/usr/local/code/ths/ai-test/src/utils.py`

**功能**:
- 文件操作工具
- 时间格式化工具
- 日志工具

### 2.4 创建主入口

**文件**: `/usr/local/code/ths/ai-test/main.py`

**功能**:
- 命令行接口
- 流程调度
- 参数解析

## 三、数据源配置详情

| 数据源 | 类型 | URL | 采集方式 |
|--------|------|-----|----------|
| 机器之心 | media | 网页抓取 | HTML解析 |
| 量子位 | media | https://www.qbitai.com/rss | RSS解析 |
| arXiv cs.AI | official | https://arxiv.org/rss/cs.AI | RSS解析 |
| Hacker News | aggregate | https://hacker-news.firebaseio.com/v0/ | API调用 |
| TechCrunch AI | aggregate | https://techcrunch.com/category/artificial-intelligence/feed | RSS解析 |

## 四、依赖与风险

### 4.1 依赖安装

```bash
pip install -r requirements.txt
```

### 4.2 潜在风险

| 风险 | 说明 | 应对措施 |
|------|------|----------|
| 网络访问限制 | 部分数据源可能需要特殊网络 | 提供fallback数据源配置 |
| RSS源不稳定 | 部分媒体RSS可能失效 | 增加重试机制 |
| 数据格式变化 | 目标网站结构可能变化 | 添加异常捕获和日志记录 |

## 五、执行步骤

1. 更新config.yaml添加数据源配置
2. 创建crawler.py爬虫模块
3. 创建utils.py工具函数
4. 创建main.py主入口
5. 安装依赖并测试