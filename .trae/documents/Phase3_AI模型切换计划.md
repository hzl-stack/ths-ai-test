# Phase 3: AI分析模块模型切换计划

## 一、需求概述

用户要求将AI分析模块从Anthropic Claude切换为GLM-5.1模型，并预留.env文件用于配置API密钥。

## 二、修改内容

### 2.1 修改分析模块

**文件**: `/usr/local/code/ths/ai-test/src/analyzer.py`

**修改内容**:
- 移除anthropic依赖
- 添加GLM-5.1 API调用逻辑
- 支持通过环境变量配置API密钥

### 2.2 创建.env文件模板

**文件**: `/usr/local/code/ths/ai-test/.env`

**内容**:
```env
# AI模型配置
AI_MODEL=glm-5.1
GLM_API_KEY=your_api_key_here
GLM_API_BASE_URL=https://api.zhipuai.com/v4/chat/completions
```

### 2.3 更新requirements.txt

**文件**: `/usr/local/code/ths/ai-test/requirements.txt`

**修改内容**:
- 添加python-dotenv依赖

### 2.4 更新配置文件

**文件**: `/usr/local/code/ths/ai-test/config/config.yaml`

**修改内容**:
- 添加AI模型配置项

## 三、GLM-5.1 API调用说明

GLM-5.1使用标准的OpenAI兼容接口，调用格式如下：

```python
import os
import requests

response = requests.post(
    os.environ.get("GLM_API_BASE_URL"),
    headers={
        "Content-Type": "application/json",
        "Authorization": f"Bearer {os.environ.get('GLM_API_KEY')}"
    },
    json={
        "model": "glm-5.1",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 1024
    }
)
```

## 四、执行步骤

1. 修改analyzer.py，替换为GLM-5.1 API调用
2. 创建.env文件模板
3. 更新requirements.txt添加python-dotenv
4. 更新config.yaml添加AI模型配置
5. 测试修改后的模块