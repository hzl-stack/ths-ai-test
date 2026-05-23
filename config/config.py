import yaml
import os
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field


@dataclass
class SystemConfig:
    name: str = "AI舆情分析日报系统"
    version: str = "1.0.0"
    language: str = "zh-CN"


@dataclass
class PathsConfig:
    source_data: str = "source-data"
    logs: str = "logs"
    data_raw: str = "data/raw"
    data_processed: str = "data/processed"
    output: str = "output"
    templates: str = "templates"


@dataclass
class CrawlerConfig:
    timeout: int = 30
    max_retries: int = 3
    retry_delay: int = 2
    user_agent: str = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
    batch_size: int = 10


@dataclass
class CleanerConfig:
    min_content_length: int = 50
    max_title_length: int = 500
    duplicate_threshold: float = 0.85


@dataclass
class AnalyzerConfig:
    batch_size: int = 5
    api_timeout: int = 60
    max_retries: int = 3


@dataclass
class ReportConfig:
    top_events_count: int = 5
    max_summary_length: int = 100
    categories: List[str] = field(default_factory=lambda: [
        "技术突破", "产品发布", "政策监管", "资本市场", "人物动态", "其他"
    ])
    sentiments: List[str] = field(default_factory=lambda: ["positive", "negative", "neutral"])


@dataclass
class DataSource:
    name: str
    type: str
    url: str
    enabled: bool = False


class Config:
    def __init__(self, config_path: Optional[str] = None):
        if config_path is None:
            config_path = Path(__file__).parent / "config.yaml"

        self.config_path = Path(config_path)
        self._load_config()

    def _load_config(self):
        with open(self.config_path, 'r', encoding='utf-8') as f:
            config_data = yaml.safe_load(f)

        system_data = config_data.get('system', {})
        self.system = SystemConfig(**system_data)

        paths_data = config_data.get('paths', {})
        self.paths = PathsConfig(**paths_data)

        crawler_data = config_data.get('crawler', {})
        self.crawler = CrawlerConfig(**crawler_data)

        cleaner_data = config_data.get('cleaner', {})
        self.cleaner = CleanerConfig(**cleaner_data)

        analyzer_data = config_data.get('analyzer', {})
        self.analyzer = AnalyzerConfig(**analyzer_data)

        report_data = config_data.get('report', {})
        self.report = ReportConfig(**report_data)

        self._data_sources: Dict[str, DataSource] = {}
        sources_data = config_data.get('data_sources', {}).get('sources', {})
        for name, source_info in sources_data.items():
            self._data_sources[name] = DataSource(
                name=name,
                type=source_info.get('type', 'media'),
                url=source_info.get('url', ''),
                enabled=source_info.get('enabled', False)
            )

    def get_enabled_sources(self) -> List[DataSource]:
        return [s for s in self._data_sources.values() if s.enabled]

    def enable_source(self, name: str) -> bool:
        if name in self._data_sources:
            self._data_sources[name].enabled = True
            return True
        return False

    def disable_source(self, name: str) -> bool:
        if name in self._data_sources:
            self._data_sources[name].enabled = False
            return True
        return False

    def add_source(self, name: str, source_type: str, url: str, enabled: bool = False):
        self._data_sources[name] = DataSource(
            name=name,
            type=source_type,
            url=url,
            enabled=enabled
        )

    def save_config(self):
        config_data = {
            'system': {
                'name': self.system.name,
                'version': self.system.version,
                'language': self.system.language
            },
            'paths': {
                'source_data': self.paths.source_data,
                'logs': self.paths.logs,
                'data_raw': self.paths.data_raw,
                'data_processed': self.paths.data_processed,
                'output': self.paths.output,
                'templates': self.paths.templates
            },
            'crawler': {
                'timeout': self.crawler.timeout,
                'max_retries': self.crawler.max_retries,
                'retry_delay': self.crawler.retry_delay,
                'user_agent': self.crawler.user_agent,
                'batch_size': self.crawler.batch_size
            },
            'cleaner': {
                'min_content_length': self.cleaner.min_content_length,
                'max_title_length': self.cleaner.max_title_length,
                'duplicate_threshold': self.cleaner.duplicate_threshold
            },
            'analyzer': {
                'batch_size': self.analyzer.batch_size,
                'api_timeout': self.analyzer.api_timeout,
                'max_retries': self.analyzer.max_retries
            },
            'report': {
                'top_events_count': self.report.top_events_count,
                'max_summary_length': self.report.max_summary_length,
                'categories': self.report.categories,
                'sentiments': self.report.sentiments
            },
            'data_sources': {
                'enabled': [s.name for s in self.get_enabled_sources()],
                'sources': {
                    name: {
                        'type': s.type,
                        'url': s.url,
                        'enabled': s.enabled
                    }
                    for name, s in self._data_sources.items()
                }
            }
        }

        with open(self.config_path, 'w', encoding='utf-8') as f:
            yaml.dump(config_data, f, allow_unicode=True, sort_keys=False)


config = Config()
