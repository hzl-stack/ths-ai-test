import os
import json
import sys
import requests
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

# 加载环境变量
from dotenv import load_dotenv
load_dotenv()

from config import config
from src.schema import NewsItem, ProcessedNews, Category, Sentiment, AnalysisResult
from src.utils import setup_logging, load_json, save_json

logger = setup_logging("analyzer")

class GLMAnalyzer:
    """GLM-5.1 新闻分析器"""
    
    def __init__(self):
        self.processed_data_path = Path(config.paths.data_processed)
        self.output_path = Path(config.paths.output)
        self.batch_size = config.analyzer.batch_size
        self.max_retries = config.analyzer.max_retries
        
        self.api_key = os.environ.get("GLM_API_KEY")
        self.api_base_url = os.environ.get("GLM_API_BASE_URL", "https://api.zhipuai.com/v4/chat/completions")
        self.model_name = os.environ.get("AI_MODEL", "glm-5.1")
        
        if not self.api_key:
            logger.warning("GLM_API_KEY 未设置，请在.env文件中配置")
    
    def process_all(self):
        """处理所有清洗后的数据"""
        logger.info("开始GLM-5.1分析...")
        
        processed_files = list(self.processed_data_path.glob("cleaned_*.json"))
        if not processed_files:
            logger.warning("未找到清洗后的数据文件")
            return
        
        latest_file = max(processed_files, key=lambda f: f.stat().st_mtime)
        logger.info(f"处理文件: {latest_file}")
        
        data = load_json(str(latest_file))
        if not data:
            logger.error("加载数据失败")
            return
        
        results = []
        errors = []
        
        for i in range(0, len(data), self.batch_size):
            batch = data[i:i+self.batch_size]
            logger.info(f"处理批次 {i//self.batch_size + 1}/{(len(data)-1)//self.batch_size + 1}")
            
            try:
                batch_results = self._analyze_batch(batch)
                results.extend(batch_results)
            except Exception as e:
                logger.error(f"处理批次失败: {e}")
                errors.append({"batch": i, "error": str(e)})
        
        self._save_results(results, errors)
        logger.info(f"分析完成，成功 {len(results)} 条，失败 {len(errors)} 条")
    
    def _analyze_batch(self, batch: List[Dict[str, Any]]) -> List[ProcessedNews]:
        """分析一批数据"""
        results = []
        
        for item in batch:
            try:
                processed = self._analyze_item(item)
                if processed:
                    results.append(processed)
            except Exception as e:
                logger.warning(f"分析条目失败: {e}")
        
        return results
    
    def _analyze_item(self, item: Dict[str, Any]) -> Optional[ProcessedNews]:
        """分析单条新闻"""
        if not self.api_key:
            logger.error("GLM_API_KEY 未配置，跳过分析")
            return None
        
        prompt = self._build_prompt(item)
        
        for attempt in range(self.max_retries):
            try:
                response = self._call_glm_api(prompt)
                if response:
                    return self._parse_response(item, response)
            except Exception as e:
                logger.warning(f"API调用失败 (尝试 {attempt+1}/{self.max_retries}): {e}")
                if attempt < self.max_retries - 1:
                    import time
                    time.sleep(2)
        
        return None
    
    def _call_glm_api(self, prompt: str) -> Optional[str]:
        """调用GLM-5.1 API"""
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }

        api_url = self.api_base_url.rstrip('/')
        if not api_url.endswith('/chat/completions'):
            api_url += '/chat/completions'

        data = {
            "model": self.model_name,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 2048,
            "temperature": 0.1
        }

        response = requests.post(api_url, headers=headers, json=data, timeout=120)
        response.raise_for_status()

        result = response.json()
        if "choices" in result and result["choices"]:
            message = result["choices"][0].get("message", {})
            content = message.get("content", "").strip()
            if not content:
                reasoning = message.get("reasoning_content", "").strip()
                if reasoning:
                    content = reasoning

            if content:
                return content

        logger.warning(f"API响应格式异常: {result}")
        return None
    
    def _build_prompt(self, item: Dict[str, Any]) -> str:
        """构建分析Prompt"""
        template = """你是一个专业的AI行业新闻分析师。请分析以下新闻，提取结构化信息。

新闻标题: {title}
新闻内容: {content}
来源: {source}
发布时间: {published_at}

请以JSON格式输出，字段说明:
- summary: 100字以内的短摘要
- keywords: 5-10个关键词列表
- category: 分类(技术突破/产品发布/政策监管/资本市场/人物动态/其他)
- sentiment: 情感倾向(positive/negative/neutral)
- importance: 重要程度1-5，5最重要
- related_companies: 提及的公司列表
- related_products: 提及的产品/项目列表

只输出JSON，不要其他内容。
"""
        
        return template.format(
            title=item.get('title', ''),
            content=item.get('content', '')[:2000],
            source=item.get('source', ''),
            published_at=item.get('published_at', '')
        )
    
    def _parse_response(self, item: Dict[str, Any], response_text: str) -> Optional[ProcessedNews]:
        """解析GLM响应"""
        try:
            # 移除markdown代码块标记
            cleaned_text = response_text.strip()
            if cleaned_text.startswith('```'):
                lines = cleaned_text.split('\n')
                cleaned_lines = [line for line in lines if not line.startswith('```')]
                cleaned_text = '\n'.join(cleaned_lines).strip()

            data = json.loads(cleaned_text)
            
            original = NewsItem(
                title=item['title'],
                content=item['content'],
                source=item['source'],
                source_type=item['source_type'],
                url=item.get('url', ''),
                published_at=datetime.fromisoformat(item['published_at']),
                extracted_at=datetime.fromisoformat(item.get('extracted_at', datetime.now().isoformat()))
            )
            
            category = data.get('category', '其他')
            if category not in [c.value for c in Category]:
                category = '其他'
            
            sentiment = data.get('sentiment', 'neutral')
            if sentiment not in [s.value for s in Sentiment]:
                sentiment = 'neutral'
            
            importance = data.get('importance', 3)
            importance = max(1, min(5, importance))
            
            return ProcessedNews(
                original=original,
                summary=data.get('summary', '')[:200],
                keywords=data.get('keywords', []),
                category=Category(category),
                sentiment=Sentiment(sentiment),
                importance=importance,
                related_companies=data.get('related_companies', []),
                related_products=data.get('related_products', [])
            )
        
        except Exception as e:
            logger.error(f"解析响应失败: {e}")
            return None
    
    def _save_results(self, results: List[ProcessedNews], errors: List[Dict[str, Any]]):
        """保存分析结果"""
        result_data = {
            'analyzed_at': datetime.now().isoformat(),
            'total_count': len(results) + len(errors),
            'success_count': len(results),
            'failed_count': len(errors),
            'results': [r.dict() for r in results],
            'errors': errors
        }
        
        filename = f"analyzed_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = self.output_path / filename
        save_json(result_data, str(filepath))
        logger.info(f"分析结果已保存到: {filepath}")
