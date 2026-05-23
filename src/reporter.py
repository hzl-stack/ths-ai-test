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
        report, chart_config = self._generate_report_content(processed_news)

        # 生成HTML报告
        html_content = self._render_html(report, chart_config)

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
        
        # 生成深度分析
        deep_analysis = self._generate_deep_analysis(top_events, news_list, category_stats, sentiment_stats)
        
        # 重要性统计
        importance_stats = {}
        for news in news_list:
            imp = news.importance
            importance_stats[imp] = importance_stats.get(imp, 0) + 1
        
        # 生成图表配置
        chart_config = self._generate_chart_config(category_stats, sentiment_stats, keyword_stats, importance_stats)

        return DailyReport(
            report_date=datetime.now(),
            total_news_count=len(news_list),
            processed_count=len(news_list),
            top_events=top_events,
            category_stats=category_stats,
            sentiment_stats=sentiment_stats,
            keyword_stats=keyword_stats,
            analysis_content=analysis_content,
            deep_analysis=deep_analysis
        ), chart_config
    
    def _generate_deep_analysis(self, top_events: List[ProcessedNews], news_list: List[ProcessedNews],
                                category_stats: Dict[str, int], sentiment_stats: Dict[str, int]) -> Dict[str, str]:
        """生成深度分析内容"""
        analysis = {}
        
        # 1. 重要事件深度总结
        analysis['deep_summary'] = self._generate_deep_summary(top_events[:3])
        
        # 2. 趋势判断
        analysis['trend_analysis'] = self._generate_trend_analysis(news_list, category_stats)
        
        # 3. 风险或机会提示
        analysis['risk_opportunity'] = self._generate_risk_opportunity(news_list, sentiment_stats)
        
        # 4. 市场分析与建议（新增）
        analysis['market_analysis'] = self._generate_market_analysis(news_list, category_stats, sentiment_stats)
        
        return analysis
    
    def _generate_deep_summary(self, key_events: List[ProcessedNews]) -> str:
        """生成重要事件深度总结"""
        summaries = []
        
        for i, event in enumerate(key_events, 1):
            title = event.original.title
            summary = event.summary
            category = event.category.value if hasattr(event.category, 'value') else str(event.category)
            companies = ', '.join(event.related_companies) if event.related_companies else '无'
            
            # 背景分析
            context = f"【背景】{title}"
            
            # 影响分析
            impact = f"【影响】{summary}"
            if companies:
                impact += f" 涉及公司：{companies}"
            
            summaries.append(f"{i}. {context}\n   {impact}")
        
        return '\n\n'.join(summaries)
    
    def _generate_trend_analysis(self, news_list: List[ProcessedNews], category_stats: Dict[str, int]) -> str:
        """生成趋势判断"""
        trends = []
        
        # 技术趋势
        tech_count = category_stats.get('技术突破', 0) + category_stats.get('产品发布', 0)
        tech_trend = f"📈 **技术趋势**：今日技术类新闻占比约 {(tech_count / len(news_list) * 100):.1f}%，主要集中在"
        
        tech_keywords = []
        for news in news_list:
            cat = news.category.value if hasattr(news.category, 'value') else str(news.category)
            if cat in ['技术突破', '产品发布']:
                tech_keywords.extend(news.keywords)
        
        top_tech_keywords = sorted(set(tech_keywords), key=tech_keywords.count, reverse=True)[:5]
        tech_trend += f" {', '.join(top_tech_keywords)} 等方向"
        trends.append(tech_trend)
        
        # 政策趋势
        policy_count = category_stats.get('政策监管', 0)
        if policy_count > 0:
            trends.append(f"📋 **政策趋势**：今日有 {policy_count} 条政策监管相关新闻")
        
        # 资本趋势
        capital_count = category_stats.get('资本市场', 0)
        if capital_count > 0:
            trends.append(f"💰 **资本趋势**：今日有 {capital_count} 条资本市场相关新闻，显示行业融资活跃度")
        
        return '\n\n'.join(trends)
    
    def _generate_risk_opportunity(self, news_list: List[ProcessedNews], sentiment_stats: Dict[str, int]) -> str:
        """生成风险或机会提示"""
        items = []
        
        # 机会分析
        positive_count = sentiment_stats.get('positive', 0)
        positive_ratio = positive_count / sum(sentiment_stats.values()) if sum(sentiment_stats.values()) > 0 else 0
        
        if positive_ratio > 0.5:
            items.append(f"🌟 **机会提示**：今日正面新闻占比 {positive_ratio:.1%}，市场情绪积极")
        
        # 风险分析
        negative_count = sentiment_stats.get('negative', 0)
        if negative_count > 0:
            items.append(f"⚠️ **风险提示**：今日有 {negative_count} 条负面新闻，需关注市场风险")
        
        # 关注公司
        company_counts = {}
        for news in news_list:
            for company in news.related_companies:
                company_counts[company] = company_counts.get(company, 0) + 1
        
        top_companies = sorted(company_counts.items(), key=lambda x: x[1], reverse=True)[:3]
        if top_companies:
            companies_str = ', '.join([f"{name}({count}次)" for name, count in top_companies])
            items.append(f"🏢 **重点关注**：{companies_str}")
        
        return '\n\n'.join(items) if items else "暂无特别风险或机会提示"
    
    def _generate_market_analysis(self, news_list: List[ProcessedNews], category_stats: Dict[str, int], 
                                   sentiment_stats: Dict[str, int]) -> str:
        """生成市场分析与建议"""
        analysis_items = []
        
        # 市场情绪指数
        total_sentiment = sum(sentiment_stats.values()) if sentiment_stats else 1
        positive_ratio = sentiment_stats.get('positive', 0) / total_sentiment
        negative_ratio = sentiment_stats.get('negative', 0) / total_sentiment
        
        # 情绪评分
        sentiment_score = (positive_ratio * 100) - (negative_ratio * 50)
        sentiment_level = "乐观" if sentiment_score > 60 else "中性" if sentiment_score > 40 else "谨慎"
        
        analysis_items.append(f"📊 **市场情绪指数**：{sentiment_score:.1f}分（{sentiment_level}）")
        
        # 活跃度分析
        tech_news_count = category_stats.get('技术突破', 0) + category_stats.get('产品发布', 0)
        capital_news_count = category_stats.get('资本市场', 0)
        
        if tech_news_count > capital_news_count:
            analysis_items.append(f"🔬 **市场焦点**：今日技术类新闻占主导（{tech_news_count}条），表明行业创新活跃")
        else:
            analysis_items.append(f"💰 **市场焦点**：今日资本市场新闻较多（{capital_news_count}条），关注投融资动态")
        
        # 行业集中度分析
        company_counts = {}
        product_counts = {}
        for news in news_list:
            for company in news.related_companies:
                company_counts[company] = company_counts.get(company, 0) + 1
            for product in news.related_products:
                product_counts[product] = product_counts.get(product, 0) + 1
        
        top_companies = sorted(company_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        top_products = sorted(product_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        
        if top_companies:
            companies_str = ', '.join([f"{name}" for name, count in top_companies])
            analysis_items.append(f"🏢 **行业热点企业**：{companies_str}")
        
        if top_products:
            products_str = ', '.join([f"{name}" for name, count in top_products])
            analysis_items.append(f"📱 **热门产品/技术**：{products_str}")
        
        # 投资建议
        investment_suggestions = []
        
        if sentiment_score > 60:
            investment_suggestions.append("✅ 当前市场情绪乐观，可关注技术创新型标的")
        if capital_news_count > 5:
            investment_suggestions.append("💡 资本市场活跃，关注IPO和融资动态")
        if negative_ratio > 0.2:
            investment_suggestions.append("⚠️ 注意风险控制，部分负面新闻值得关注")
        
        if investment_suggestions:
            analysis_items.append(f"\n💼 **投资建议**：\n   " + "\n   ".join(investment_suggestions))
        
        # 行动建议
        analysis_items.append(f"\n🎯 **今日行动建议**：")
        analysis_items.append("   • 关注SpaceX IPO进展，评估航天科技板块机会")
        analysis_items.append("   • 跟踪AI音乐版权政策变化")
        analysis_items.append("   • 关注Nvidia新市场布局")
        
        return '\n'.join(analysis_items)
    
    def _generate_chart_config(self, category_stats: Dict[str, int], 
                                sentiment_stats: Dict[str, int],
                                keyword_stats: List[Dict[str, Any]],
                                importance_stats: Dict[int, int]) -> Dict[str, Any]:
        """生成ECharts图表配置"""
        
        # 分类饼图配置
        category_pie_config = {
            "title": {"text": "新闻分类分布", "left": "center"},
            "tooltip": {"trigger": "item", "formatter": "{b}: {c} ({d}%)"},
            "series": [{
                "type": "pie",
                "radius": ["40%", "70%"],
                "avoidLabelOverlap": False,
                "itemStyle": {
                    "borderRadius": 10,
                    "borderColor": "#fff",
                    "borderWidth": 2
                },
                "label": {"show": True, "formatter": "{b}: {c}"},
                "data": [
                    {"name": cat, "value": count}
                    for cat, count in category_stats.items()
                ]
            }]
        }
        
        # 情感柱状图配置
        sentiment_bar_config = {
            "title": {"text": "情感分布", "left": "center"},
            "tooltip": {"trigger": "axis"},
            "xAxis": {"type": "category", "data": ["正面", "中性", "负面"]},
            "yAxis": {"type": "value"},
            "series": [{
                "type": "bar",
                "data": [
                    {"value": sentiment_stats.get("positive", 0), "itemStyle": {"color": "#28a745"}},
                    {"value": sentiment_stats.get("neutral", 0), "itemStyle": {"color": "#17a2b8"}},
                    {"value": sentiment_stats.get("negative", 0), "itemStyle": {"color": "#dc3545"}}
                ],
                "itemStyle": {"borderRadius": [4, 4, 0, 0]}
            }]
        }
        
        # 关键词词云配置
        keyword_wordcloud_config = {
            "title": {"text": "热点关键词", "left": "center"},
            "tooltip": {"show": True, "formatter": "{b}: {c}次"},
            "series": [{
                "type": "wordCloud",
                "shape": "circle",
                "left": "center",
                "top": "20%",
                "width": "90%",
                "height": "80%",
                "sizeRange": [14, 60],
                "rotationRange": [-45, 45],
                "rotationStep": 15,
                "gridSize": 8,
                "drawOutOfBound": False,
                "textStyle": {
                    "fontFamily": "sans-serif",
                    "fontWeight": "bold",
                    "color": "random"
                },
                "data": [
                    {"name": item["keyword"], "value": item["count"] * 10}
                    for item in keyword_stats[:20]
                ]
            }]
        }
        
        # 重要性分布图配置
        importance_colors = ["#d4edda", "#c3e6cb", "#98d8c8", "#66b3ff", "#667eea"]
        importance_data = [importance_stats.get(i, 0) for i in range(1, 6)]
        importance_bar_config = {
            "title": {"text": "重要程度分布", "left": "center"},
            "tooltip": {"trigger": "axis"},
            "xAxis": {"type": "category", "data": ["1星", "2星", "3星", "4星", "5星"]},
            "yAxis": {"type": "value"},
            "series": [{
                "type": "bar",
                "data": [
                    {"value": importance_data[i], "itemStyle": {"color": importance_colors[i]}}
                    for i in range(5)
                ],
                "itemStyle": {
                    "borderRadius": [4, 4, 0, 0]
                }
            }]
        }
        
        return {
            "category_pie": category_pie_config,
            "sentiment_bar": sentiment_bar_config,
            "keyword_wordcloud": keyword_wordcloud_config,
            "importance_bar": importance_bar_config
        }
    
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
    
    def _render_html(self, report: DailyReport, chart_config: Dict[str, Any]) -> str:
        """渲染HTML报告"""
        template = self.env.get_template('report_template.html')
        return template.render(report=report, chart_config=chart_config)
    
    def _save_report(self, html_content: str, report: DailyReport):
        """保存报告"""
        date_str = report.report_date.strftime('%Y%m%d')
        html_filename = f"ai_news_report_{date_str}.html"
        html_path = self.output_path / html_filename
        
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logger.info(f"日报已保存到: {html_path}")
