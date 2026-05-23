import json
import os
import logging
import sys
from datetime import datetime
from typing import Any, Dict, List
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from config import config

def setup_logging(name: str = "ai-news-crawler") -> logging.Logger:
    """配置日志记录"""
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    
    if not logger.handlers:
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        logs_dir = Path(config.paths.logs)
        logs_dir.mkdir(parents=True, exist_ok=True)
        
        file_handler = logging.FileHandler(
            logs_dir / f'{name}.log',
            encoding='utf-8'
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger

def save_json(data: Any, file_path: str) -> bool:
    """保存数据为JSON文件"""
    try:
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2, default=json_serializer)

        return True
    except Exception as e:
        logger = setup_logging()
        logger.error(f"保存JSON文件失败: {e}")
        return False

def save_text(content: str, file_path: str) -> bool:
    """保存文本内容到文件"""
    try:
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)

        return True
    except Exception as e:
        logger = setup_logging()
        logger.error(f"保存文本文件失败: {e}")
        return False

def load_json(file_path: str) -> Any:
    """加载JSON文件"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return None
    except Exception as e:
        logger = setup_logging()
        logger.error(f"加载JSON文件失败: {e}")
        return None

def json_serializer(obj: Any) -> Any:
    """JSON序列化自定义对象"""
    if isinstance(obj, datetime):
        return obj.isoformat()
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")

def format_datetime(dt_str: str, input_format: str = None) -> datetime:
    """解析时间字符串为datetime对象"""
    formats = [
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d",
        "%a, %d %b %Y %H:%M:%S %Z",
    ]
    
    if input_format:
        try:
            return datetime.strptime(dt_str, input_format)
        except ValueError:
            pass
    
    for fmt in formats:
        try:
            return datetime.strptime(dt_str, fmt)
        except ValueError:
            continue
    
    return datetime.now()

def sanitize_filename(filename: str) -> str:
    """清理文件名中的非法字符"""
    illegal_chars = r'\/:*?"<>|'
    for char in illegal_chars:
        filename = filename.replace(char, '_')
    return filename[:100]

def get_data_filename(source_name: str, extension: str = "json") -> str:
    """生成数据文件名"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    sanitized_name = sanitize_filename(source_name)
    return f"{sanitized_name}_{timestamp}.{extension}"

def get_raw_data_path(source_name: str, base_path: str = "data/raw") -> str:
    """获取原始数据保存路径"""
    filename = get_data_filename(source_name)
    return os.path.join(base_path, filename)

def get_source_data_path(source_name: str) -> str:
    """获取原始抓取数据保存路径"""
    filename = get_data_filename(source_name)
    return os.path.join(config.paths.source_data, filename)

def get_raw_source_data_path(source_name: str, extension: str = "html") -> str:
    """获取原始响应数据保存路径"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    sanitized_name = sanitize_filename(source_name)
    filename = f"{sanitized_name}_raw_{timestamp}.{extension}"
    return os.path.join(config.paths.source_data, "raw", filename)

def deduplicate_by_title(items: List[Dict[str, Any]], threshold: float = 0.85) -> List[Dict[str, Any]]:
    """根据标题去重"""
    if not items:
        return []
    
    unique_items = []
    titles = []
    
    for item in items:
        title = item.get('title', '').lower().strip()
        is_duplicate = False
        
        for existing_title in titles:
            similarity = calculate_similarity(title, existing_title)
            if similarity >= threshold:
                is_duplicate = True
                break
        
        if not is_duplicate:
            unique_items.append(item)
            titles.append(title)
    
    return unique_items

def calculate_similarity(str1: str, str2: str) -> float:
    """计算两个字符串的相似度（Jaccard相似度）"""
    set1 = set(str1.split())
    set2 = set(str2.split())
    
    if not set1 and not set2:
        return 1.0
    if not set1 or not set2:
        return 0.0
    
    intersection = len(set1 & set2)
    union = len(set1 | set2)
    
    return intersection / union
