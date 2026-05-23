# P1: 修复arXiv数据源计划

## 一、问题分析

**现象**: arXiv RSS返回0条数据

**可能原因**:
1. arXiv RSS URL变更（当前使用 http://export.arxiv.org/rss/cs.AI）
2. RSS解析问题
3. 网络访问问题

## 二、排查步骤

### 2.1 验证arXiv RSS是否可访问

```bash
curl -I http://export.arxiv.org/rss/cs.AI
```

### 2.2 检查原始响应内容

查看已保存的原始文件：`source-data/raw/arxiv_cs_ai_raw_*.xml`

### 2.3 对比RSS条目结构

与量子位、TechCrunch的RSS解析进行对比

## 三、修复方案

### 方案A: 更换RSS地址

尝试不同的arXiv RSS地址：
- https://arxiv.org/rss/cs.AI
- http://export.arxiv.org/rss/cs.AI
- https://arxiv.org/rss/cs.CL (计算语言学)
- https://arxiv.org/rss/cs.LG (机器学习)

### 方案B: 修复解析逻辑

如果RSS内容正常但解析失败，调整feedparser解析方式

## 四、执行步骤

1. 手动测试arXiv RSS可访问性
2. 查看原始响应内容
3. 确定问题根因
4. 应用修复方案
5. 重新测试验证
