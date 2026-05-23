import os
import re
import sys
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from config import config
from src.schema import NewsItem, SourceType
from src.utils import setup_logging, load_json, save_json, deduplicate_by_title

logger = setup_logging("cleaner")

class DataCleaner:
    """数据清洗器"""
    
    def __init__(self):
        self.source_data_path = Path(config.paths.source_data)
        self.processed_data_path = Path(config.paths.data_processed)
        self.min_content_length = config.cleaner.min_content_length
        self.max_title_length = config.cleaner.max_title_length
        self.duplicate_threshold = config.cleaner.duplicate_threshold
    
    def clean_all(self):
        """清洗所有原始数据"""
        logger.info("开始清洗所有数据")
        
        all_cleaned = []
        raw_files = list(self.source_data_path.glob("*.json"))
        
        for file_path in raw_files:
            logger.info(f"处理文件: {file_path.name}")
            try:
                data = load_json(str(file_path))
                if data:
                    cleaned = self.clean_data(data)
                    all_cleaned.extend(cleaned)
            except Exception as e:
                logger.error(f"处理文件失败 {file_path.name}: {e}")
        
        if all_cleaned:
            all_cleaned = deduplicate_by_title(all_cleaned, self.duplicate_threshold)
            self.save_cleaned_data(all_cleaned)
            logger.info(f"清洗完成，共 {len(all_cleaned)} 条数据")
    
    def clean_data(self, raw_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """清洗单批数据"""
        cleaned = []
        
        for item in raw_data:
            try:
                cleaned_item = self._clean_item(item)
                if cleaned_item:
                    cleaned.append(cleaned_item)
            except Exception as e:
                logger.warning(f"清洗条目失败: {e}")
        
        return cleaned
    
    def _clean_item(self, item: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """清洗单条数据"""
        # 验证必需字段
        title = item.get('title', '').strip()
        if not title:
            return None
        
        # 标题长度限制
        if len(title) > self.max_title_length:
            title = title[:self.max_title_length]
        
        content = item.get('content', '').strip()
        
        # 内容长度限制
        if len(content) < self.min_content_length:
            return None
        
        # 清理HTML标签
        content = self._remove_html(content)
        title = self._remove_html(title)
        
        # 清理特殊字符
        content = self._clean_special_chars(content)
        title = self._clean_special_chars(title)
        
        # 规范化时间格式
        published_at = item.get('published_at')
        if published_at:
            published_at = self._normalize_datetime(published_at)
        
        extracted_at = item.get('extracted_at')
        if extracted_at:
            extracted_at = self._normalize_datetime(extracted_at)
        
        source_type = item.get('source_type', 'media')
        if isinstance(source_type, str):
            try:
                source_type = SourceType(source_type).value
            except ValueError:
                source_type = 'media'
        
        return {
            'title': title,
            'content': content[:3000],
            'source': item.get('source', ''),
            'source_type': source_type,
            'url': item.get('url', ''),
            'published_at': published_at,
            'extracted_at': extracted_at
        }
    
    def _remove_html(self, text: str) -> str:
        """移除HTML标签"""
        return re.sub(r'<[^>]*>', '', text)
    
    def _clean_special_chars(self, text: str) -> str:
        """清理特殊字符"""
        # 移除控制字符
        text = re.sub(r'[\x00-\x1F\x7F-\x9F]', '', text)
        # 移除多余空白
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    def _normalize_datetime(self, dt_str: str) -> str:
        """规范化时间格式"""
        if isinstance(dt_str, str):
            # 尝试解析多种格式
            formats = [
                "%Y-%m-%dT%H:%M:%S.%f",
                "%Y-%m-%dT%H:%M:%S",
                "%Y-%m-%d %H:%M:%S",
                "%Y-%m-%d"
            ]
            
            for fmt in formats:
                try:
                    dt = datetime.strptime(dt_str[:19], fmt)
                    return dt.isoformat()
                except ValueError:
                    continue
        
        return datetime.now().isoformat()
    
    def save_cleaned_data(self, data: List[Dict[str, Any]]):
        """保存清洗后的数据"""
        filename = f"cleaned_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = self.processed_data_path / filename
        save_json(data, str(filepath))
        logger.info(f"清洗后的数据已保存到: {filepath}")
