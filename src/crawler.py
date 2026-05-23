import httpx
import feedparser
import json
import sys
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from config import config
from src.schema import NewsItem, SourceType, CrawlerResult
from src.utils import setup_logging, save_json, save_text, format_datetime, get_source_data_path, get_raw_source_data_path

logger = setup_logging("crawler")

class BaseCrawler:
    """爬虫基类"""
    
    def __init__(self, source_name: str, source_type: str, url: str):
        self.source_name = source_name
        self.source_type = source_type
        self.url = url
        self.timeout = config.crawler.timeout
        self.max_retries = config.crawler.max_retries
        self.user_agent = config.crawler.user_agent
        
    async def fetch(self) -> CrawlerResult:
        """获取数据（需子类实现）"""
        raise NotImplementedError
    
    def save_results(self, news_items: List[NewsItem]) -> bool:
        """保存抓取结果"""
        data = [item.dict() for item in news_items]
        file_path = get_source_data_path(self.source_name)
        return save_json(data, file_path)
    
    def save_raw_response(self, content: str, extension: str = "html") -> bool:
        """保存原始响应内容"""
        file_path = get_raw_source_data_path(self.source_name, extension)
        return save_text(content, file_path)

class RSSCrawler(BaseCrawler):
    """RSS订阅爬虫"""
    
    async def fetch(self) -> CrawlerResult:
        logger.info(f"开始抓取 RSS: {self.source_name}")
        
        try:
            headers = {'User-Agent': self.user_agent}
            async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
                response = await client.get(self.url, headers=headers)
                response.raise_for_status()
                
                raw_content = response.text
                self.save_raw_response(raw_content, "xml")
                
                feed = feedparser.parse(raw_content)
                
                news_items = []
                for entry in feed.entries:
                    try:
                        item = self._parse_entry(entry)
                        if item:
                            news_items.append(item)
                    except Exception as e:
                        logger.warning(f"解析条目失败: {e}")
                
                logger.info(f"成功抓取 {len(news_items)} 条新闻")
                return CrawlerResult(
                    source=self.source_name,
                    success=True,
                    news_count=len(news_items),
                    raw_data=news_items
                )
                
        except Exception as e:
            logger.error(f"抓取失败: {e}")
            return CrawlerResult(
                source=self.source_name,
                success=False,
                error_message=str(e)
            )
    
    def _parse_entry(self, entry: dict) -> Optional[NewsItem]:
        """解析RSS条目"""
        title = entry.get('title', '').strip()
        if not title:
            return None
        
        content = ''
        if hasattr(entry, 'content') and entry.content:
            content = entry.content[0].get('value', '')
        elif hasattr(entry, 'summary'):
            content = entry.summary
        
        content = content.strip()[:2000] if content else ''
        
        url = entry.get('link', '')
        if not url:
            return None
        
        published_at = datetime.now()
        if hasattr(entry, 'published'):
            published_at = format_datetime(entry.published)
        elif hasattr(entry, 'updated'):
            published_at = format_datetime(entry.updated)
        
        source_type = SourceType(self.source_type)
        
        return NewsItem(
            title=title,
            content=content,
            source=self.source_name,
            source_type=source_type,
            url=url,
            published_at=published_at,
            extracted_at=datetime.now()
        )

class ArxivCrawler(BaseCrawler):
    """arXiv Atom API爬虫"""

    async def fetch(self) -> CrawlerResult:
        logger.info(f"开始抓取 arXiv")
        
        try:
            headers = {'User-Agent': self.user_agent}
            async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
                response = await client.get(self.url, headers=headers)
                response.raise_for_status()
                
                raw_content = response.text
                self.save_raw_response(raw_content, "xml")
                
                news_items = self._parse_atom_response(raw_content)
                
                logger.info(f"成功抓取 {len(news_items)} 条论文")
                return CrawlerResult(
                    source=self.source_name,
                    success=True,
                    news_count=len(news_items),
                    raw_data=news_items
                )
                
        except Exception as e:
            logger.error(f"抓取失败: {e}")
            return CrawlerResult(
                source=self.source_name,
                success=False,
                error_message=str(e)
            )
    
    def _parse_atom_response(self, xml_content: str) -> List[NewsItem]:
        """解析Atom格式响应"""
        from xml.etree import ElementTree as ET

        news_items = []

        try:
            root = ET.fromstring(xml_content)
            ns = {'atom': 'http://www.w3.org/2005/Atom'}

            for entry in root.findall('atom:entry', ns):
                try:
                    title = entry.find('atom:title', ns)
                    title_text = title.text.strip() if title is not None and title.text else ''

                    if not title_text:
                        continue

                    summary_elem = entry.find('atom:summary', ns)
                    summary_text = summary_elem.text.strip() if summary_elem is not None and summary_elem.text else ''

                    if not summary_text:
                        content_elem = entry.find('atom:content', ns)
                        summary_text = content_elem.text.strip() if content_elem is not None and content_elem.text else ''

                    link_elem = entry.find("atom:link[@rel='alternate']", ns)
                    if link_elem is None:
                        for link in entry.findall('atom:link', ns):
                            if link.get('type') == 'text/html':
                                link_elem = link
                                break

                    url = link_elem.get('href', '') if link_elem is not None else ''

                    published_elem = entry.find('atom:published', ns)
                    updated_elem = entry.find('atom:updated', ns)

                    published_at = datetime.now()
                    if published_elem is not None and published_elem.text:
                        published_at = format_datetime(published_elem.text)
                    elif updated_elem is not None and updated_elem.text:
                        published_at = format_datetime(updated_elem.text)

                    source_type = SourceType(self.source_type)

                    content = summary_text[:2000] if summary_text else 'No summary available'

                    news_items.append(NewsItem(
                        title=title_text,
                        content=content,
                        source=self.source_name,
                        source_type=source_type,
                        url=url,
                        published_at=published_at,
                        extracted_at=datetime.now()
                    ))

                except Exception as e:
                    logger.warning(f"解析论文条目失败: {e}")
                    continue

        except Exception as e:
            logger.error(f"解析Atom响应失败: {e}")

        return news_items

class HackerNewsCrawler(BaseCrawler):
    """Hacker News API爬虫"""
    
    async def fetch(self) -> CrawlerResult:
        logger.info(f"开始抓取 Hacker News")
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                top_stories_url = f"{self.url}topstories.json"
                response = await client.get(top_stories_url)
                response.raise_for_status()
                
                top_story_ids = response.json()[:30]
                self.save_raw_response(response.text, "json")
                
                news_items = []
                raw_items = []
                for story_id in top_story_ids:
                    try:
                        story_url = f"{self.url}item/{story_id}.json"
                        story_response = await client.get(story_url)
                        story_data = story_response.json()
                        raw_items.append(story_data)
                        
                        item = self._parse_story(story_data)
                        if item:
                            news_items.append(item)
                    except Exception as e:
                        logger.warning(f"解析故事失败 {story_id}: {e}")
                
                if raw_items:
                    self.save_raw_response(json.dumps(raw_items, ensure_ascii=False), "json")
                
                logger.info(f"成功抓取 {len(news_items)} 条新闻")
                return CrawlerResult(
                    source=self.source_name,
                    success=True,
                    news_count=len(news_items),
                    raw_data=news_items
                )
                
        except Exception as e:
            logger.error(f"抓取失败: {e}")
            return CrawlerResult(
                source=self.source_name,
                success=False,
                error_message=str(e)
            )
    
    def _parse_story(self, story: dict) -> Optional[NewsItem]:
        """解析HN故事"""
        title = story.get('title', '').strip()
        if not title:
            return None
        
        # 过滤非AI相关的内容（简单关键词过滤）
        ai_keywords = ['ai', 'artificial', 'machine', 'llm', 'gpt', 'deep', 'neural']
        title_lower = title.lower()
        has_ai_keyword = any(keyword in title_lower for keyword in ai_keywords)
        
        if not has_ai_keyword:
            return None
        
        url = story.get('url', '')
        if not url:
            # 如果没有外部链接，使用HN的讨论链接
            url = f"https://news.ycombinator.com/item?id={story.get('id', '')}"
        
        content = story.get('text', '')[:2000]
        if not content and url:
            content = f"See full article: {url}"
        
        timestamp = story.get('time', 0)
        published_at = datetime.fromtimestamp(timestamp) if timestamp else datetime.now()
        
        source_type = SourceType(self.source_type)
        
        return NewsItem(
            title=title,
            content=content,
            source=self.source_name,
            source_type=source_type,
            url=url,
            published_at=published_at,
            extracted_at=datetime.now()
        )

class CrawlerManager:
    """爬虫管理器"""
    
    def __init__(self):
        self.crawlers: List[BaseCrawler] = []
    
    def register_crawler(self, crawler: BaseCrawler):
        """注册爬虫"""
        self.crawlers.append(crawler)
    
    async def crawl_all(self) -> List[CrawlerResult]:
        """运行所有爬虫"""
        results = []
        
        for crawler in self.crawlers:
            result = await crawler.fetch()
            results.append(result)
            
            if result.success and result.raw_data:
                crawler.save_results(result.raw_data)
        
        return results

def create_crawlers() -> CrawlerManager:
    """创建所有爬虫"""
    manager = CrawlerManager()
    
    for source_name, source_info in config._data_sources.items():
        if not source_info.enabled:
            continue
        
        url = source_info.url
        source_type = source_info.type
        
        if source_name == 'arxiv_cs_ai':
            manager.register_crawler(ArxivCrawler(source_name, source_type, url))
        elif source_name == 'hacker_news':
            manager.register_crawler(HackerNewsCrawler(source_name, source_type, url))
        else:
            manager.register_crawler(RSSCrawler(source_name, source_type, url))
    
    return manager
