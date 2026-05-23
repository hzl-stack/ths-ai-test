import os
import json
import sys
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from jinja2 import Environment, FileSystemLoader

from config import config
from src.schema import ProcessedNews, DailyReport, Category
from src.utils import setup_logging, load_json

logger = setup_logging("reporter")

class DailyReporter:
    """日报生成器"""
    
    def __init__(self):
        self.output_path = Path(config.paths.output)
        self.template_path = Path(config.paths.templates)
        self.top_events_count = config.report.top_events_count
        
        self.env = Environment(
            loader=FileSystemLoader(str(self.template_path)),
            autoescape=True
        )
    
    def generate_report(self):
        """生成日报"""
        logger.info("开始生成日报...")
        
        # 加载分析结果
        analyzed_files = list(self.output_path.glob("analyzed_*.json"))
        if not analyzed_files:
            logger.warning("未找到分析结果文件")
            return
        
        latest_file = max(analyzed_files, key=lambda f: f.stat().st_mtime)
        logger.info(f"加载分析结果: {latest_file}")
        
        data = load_json(str(latest_file))
        if not data:
            logger.error("加载分析结果失败")
            return
        
        processed_news = self._parse_results(data.get('results', []))
        
        # 生成日报内容
        report = self._generate_report_content(processed_news)
        
        # 生成HTML报告
        html_content = self._render_html(report)
        
        # 保存报告
        self._save_report(html_content, report)
        
        logger.info("日报生成完成")
    
    def _parse_results(self, results: List[Dict[str, Any]]) -> List[ProcessedNews]:
        """解析分析结果"""
        news_list = []
        
        for item in results:
            try:
                news = ProcessedNews(**item)
                news_list.append(news)
            except Exception as e:
                logger.warning(f"解析结果失败: {e}")
        
        return news_list
    
    def _generate_report_content(self, news_list: List[ProcessedNews]) -> DailyReport:
        """生成日报内容"""
        # 按重要程度排序
        sorted_news = sorted(news_list, key=lambda x: x.importance, reverse=True)
        top_events = sorted_news[:self.top_events_count]
        
        # 分类统计
        category_stats = {}
        for news in news_list:
            cat = news.category.value if hasattr(news.category, 'value') else str(news.category)
            category_stats[cat] = category_stats.get(cat, 0) + 1
        
        # 情感统计
        sentiment_stats = {'positive': 0, 'negative': 0, 'neutral': 0}
        for news in news_list:
            sent = news.sentiment.value if hasattr(news.sentiment, 'value') else str(news.sentiment)
            if sent in sentiment_stats:
                sentiment_stats[sent] += 1
        
        # 关键词统计
        keyword_counts = {}
        for news in news_list:
            for keyword in news.keywords:
                keyword_counts[keyword] = keyword_counts.get(keyword, 0) + 1
        
        keyword_stats = [
            {'keyword': k, 'count': v}
            for k, v in sorted(keyword_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        ]
        
        # 生成分析内容
        analysis_content = self._generate_analysis(top_events, category_stats, keyword_stats)
        
        return DailyReport(
            report_date=datetime.now(),
            total_news_count=len(news_list),
            processed_count=len(news_list),
            top_events=top_events,
            category_stats=category_stats,
            sentiment_stats=sentiment_stats,
            keyword_stats=keyword_stats,
            analysis_content=analysis_content
        )
    
    def _generate_analysis(self, top_events: List[ProcessedNews], 
                          category_stats: Dict[str, int],
                          keyword_stats: List[Dict[str, Any]]) -> str:
        """生成分析内容"""
        analysis = []
        
        # 今日热点
        analysis.append("## 今日AI领域主要热点")
        for i, event in enumerate(top_events[:3], 1):
            analysis.append(f"{i}. **{event.original.title}**")
            analysis.append(f"   - 来源: {event.original.source}")
            analysis.append(f"   - 重要程度: {'★' * event.importance}")
            analysis.append(f"   - 摘要: {event.summary}")
        
        # 分类分析
        analysis.append("\n## 分类分析")
        total = sum(category_stats.values())
        for cat, count in category_stats.items():
            percentage = (count / total) * 100
            analysis.append(f"- {cat}: {count}条 ({percentage:.1f}%)")
        
        # 关键词分析
        analysis.append("\n## 热点关键词")
        for kw in keyword_stats[:5]:
            analysis.append(f"- {kw['keyword']}: {kw['count']}次提及")
        
        return '\n'.join(analysis)
    
    def _render_html(self, report: DailyReport) -> str:
        """渲染HTML报告"""
        template = self.env.get_template('report_template.html')
        return template.render(report=report)
    
    def _save_report(self, html_content: str, report: DailyReport):
        """保存报告"""
        date_str = report.report_date.strftime('%Y%m%d')
        html_filename = f"ai_news_report_{date_str}.html"
        html_path = self.output_path / html_filename
        
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logger.info(f"日报已保存到: {html_path}")
