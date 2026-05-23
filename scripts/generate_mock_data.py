import json
import sys
import os
from datetime import datetime, timedelta
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils import save_json

def generate_mock_data():
    """生成模拟分析数据"""
    mock_results = []
    
    # 模拟新闻数据
    news_items = [
        {
            "title": "OpenAI发布GPT-5，性能提升300%",
            "content": "OpenAI今日正式发布GPT-5大型语言模型，声称在各项基准测试中性能提升300%，支持多模态理解和推理能力大幅增强。",
            "source": "TechCrunch AI",
            "source_type": "aggregate",
            "url": "https://techcrunch.com/openai-gpt5-release",
            "published_at": (datetime.now() - timedelta(hours=2)).isoformat(),
            "extracted_at": datetime.now().isoformat()
        },
        {
            "title": "谷歌DeepMind推出新一代AlphaGo Zero",
            "content": "谷歌DeepMind宣布推出新一代AlphaGo Zero，采用全新的自监督学习架构，在围棋、国际象棋等领域达到超越人类的水平。",
            "source": "量子位",
            "source_type": "media",
            "url": "https://www.qbitai.com/google-deepmind-alphago",
            "published_at": (datetime.now() - timedelta(hours=5)).isoformat(),
            "extracted_at": datetime.now().isoformat()
        },
        {
            "title": "微软宣布AI Copilot全面整合Office 365",
            "content": "微软宣布将AI助手Copilot全面整合到Office 365套件中，包括Word、Excel、PowerPoint等应用，提升办公效率。",
            "source": "TechCrunch AI",
            "source_type": "aggregate",
            "url": "https://techcrunch.com/microsoft-copilot-office365",
            "published_at": (datetime.now() - timedelta(hours=8)).isoformat(),
            "extracted_at": datetime.now().isoformat()
        },
        {
            "title": "国产大模型GLM-5.1发布，参数规模达1.2万亿",
            "content": "智谱AI正式发布GLM-5.1大模型，参数规模达到1.2万亿，支持多语言理解和代码生成，性能达到国际领先水平。",
            "source": "量子位",
            "source_type": "media",
            "url": "https://www.qbitai.com/glm-51-release",
            "published_at": (datetime.now() - timedelta(hours=3)).isoformat(),
            "extracted_at": datetime.now().isoformat()
        },
        {
            "title": "欧盟AI法案正式生效，严格监管生成式AI",
            "content": "欧盟AI法案正式生效，对生成式AI实施严格监管，要求企业披露AI训练数据来源，确保算法透明度。",
            "source": "Hacker News",
            "source_type": "aggregate",
            "url": "https://news.ycombinator.com/item?id=12345",
            "published_at": (datetime.now() - timedelta(hours=6)).isoformat(),
            "extracted_at": datetime.now().isoformat()
        },
        {
            "title": "英伟达发布新一代GPU H200，AI训练速度提升2倍",
            "content": "英伟达发布新一代Hopper架构GPU H200，采用HBM3e内存，AI训练速度相比上一代提升2倍。",
            "source": "TechCrunch AI",
            "source_type": "aggregate",
            "url": "https://techcrunch.com/nvidia-h200-gpu",
            "published_at": (datetime.now() - timedelta(hours=10)).isoformat(),
            "extracted_at": datetime.now().isoformat()
        },
        {
            "title": "Meta开源Llama 3，支持商业使用",
            "content": "Meta宣布开源Llama 3大型语言模型，支持商业使用，参数规模达700亿，性能接近GPT-4水平。",
            "source": "Hacker News",
            "source_type": "aggregate",
            "url": "https://news.ycombinator.com/item?id=67890",
            "published_at": (datetime.now() - timedelta(hours=12)).isoformat(),
            "extracted_at": datetime.now().isoformat()
        },
        {
            "title": "阿里巴巴达摩院发布通义千问2.0",
            "content": "阿里巴巴达摩院发布通义千问2.0大模型，在多轮对话、逻辑推理等方面有显著提升，已在阿里云全面上线。",
            "source": "量子位",
            "source_type": "media",
            "url": "https://www.qbitai.com/alibaba-tongyi-20",
            "published_at": (datetime.now() - timedelta(hours=15)).isoformat(),
            "extracted_at": datetime.now().isoformat()
        }
    ]
    
    categories = ["技术突破", "产品发布", "政策监管", "资本市场", "人物动态", "其他"]
    sentiments = ["positive", "negative", "neutral"]
    
    for i, news in enumerate(news_items):
        result = {
            "original": news,
            "summary": news["content"][:80] + "...",
            "keywords": [kw.strip() for kw in news["title"].split("，")[:3] + ["AI", "大模型"]],
            "category": categories[i % len(categories)],
            "sentiment": sentiments[i % len(sentiments)],
            "importance": min(5, max(1, 5 - i // 2)),
            "related_companies": [news["source"]],
            "related_products": ["AI模型"]
        }
        mock_results.append(result)
    
    data = {
        "analyzed_at": datetime.now().isoformat(),
        "total_count": len(mock_results),
        "success_count": len(mock_results),
        "failed_count": 0,
        "results": mock_results,
        "errors": []
    }
    
    save_json(data, "output/analyzed_mock.json")
    print("✅ 模拟数据生成完成")

if __name__ == "__main__":
    generate_mock_data()
