import os
import requests
import json
from dotenv import load_dotenv
load_dotenv()

api_key = os.environ.get('GLM_API_KEY')
api_url = os.environ.get('GLM_API_BASE_URL').rstrip('/') + '/chat/completions'

prompt = '''你是一个专业的AI行业新闻分析师。请分析以下新闻，提取结构化信息。

新闻标题: OpenAI发布GPT-5，性能提升300%
新闻内容: OpenAI今日正式发布GPT-5大型语言模型，声称在各项基准测试中性能提升300%。
来源: TechCrunch AI
发布时间: 2026-05-23

请以JSON格式输出，字段说明:
- summary: 100字以内的短摘要
- keywords: 5-10个关键词列表
- category: 分类(技术突破/产品发布/政策监管/资本市场/人物动态/其他)
- sentiment: 情感倾向(positive/negative/neutral)
- importance: 重要程度1-5，5最重要
- related_companies: 提及的公司列表
- related_products: 提及的产品/项目列表

只输出JSON，不要其他内容。'''

data = {
    'model': 'glm-5.1',
    'messages': [{'role': 'user', 'content': prompt}],
    'max_tokens': 1024,
    'temperature': 0.1
}

headers = {'Content-Type': 'application/json', 'Authorization': f'Bearer {api_key}'}
response = requests.post(api_url, headers=headers, json=data, timeout=120)
result = response.json()
msg = result['choices'][0]['message']

content = msg.get('content', '').strip()
reasoning = msg.get('reasoning_content', '').strip()

print('=== Content ===')
print(content[:500] if content else 'EMPTY')

print('\n=== Has Reasoning ===')
print(bool(reasoning))

# Try to parse as JSON
if content:
    try:
        parsed = json.loads(content)
        print('\n=== JSON Parsed Successfully ===')
        print(parsed)
    except:
        print('\n=== Not valid JSON ===')
