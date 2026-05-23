from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import List, Optional, Dict, Any
from enum import Enum


class SourceType(str, Enum):
    MEDIA = "media"
    OFFICIAL = "official"
    SOCIAL = "social"
    AGGREGATE = "aggregate"


class Category(str, Enum):
    TECH_BREAKTHROUGH = "技术突破"
    PRODUCT_LAUNCH = "产品发布"
    POLICY_REGULATION = "政策监管"
    CAPITAL_MARKET = "资本市场"
    PERSON_DYNAMIC = "人物动态"
    OTHER = "其他"


class Sentiment(str, Enum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"


class NewsItem(BaseModel):
    title: str = Field(..., description="新闻标题")
    content: str = Field(..., description="正文内容或摘要")
    source: str = Field(..., description="来源媒体名称")
    source_type: SourceType = Field(..., description="来源类型")
    url: str = Field(..., description="原文链接")
    published_at: datetime = Field(..., description="发布时间")
    extracted_at: datetime = Field(default_factory=datetime.now, description="抓取时间")

    @field_validator('title')
    @classmethod
    def title_must_not_be_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError('标题不能为空')
        return v.strip()

    @field_validator('content')
    @classmethod
    def content_must_not_be_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError('内容不能为空')
        return v.strip()

    @field_validator('url')
    @classmethod
    def url_must_be_valid(cls, v: str) -> str:
        if not v.startswith(('http://', 'https://')):
            raise ValueError('URL必须以http://或https://开头')
        return v


class ProcessedNews(BaseModel):
    original: NewsItem = Field(..., description="原始数据")
    summary: str = Field(..., description="AI生成的短摘要(100字内)")
    keywords: List[str] = Field(default_factory=list, description="提取的关键词(5-10个)")
    category: Category = Field(..., description="分类")
    sentiment: Sentiment = Field(..., description="情感倾向")
    importance: int = Field(..., ge=1, le=5, description="重要程度1-5")
    related_companies: List[str] = Field(default_factory=list, description="提及的公司/组织")
    related_products: List[str] = Field(default_factory=list, description="提及的产品/项目列表")

    @field_validator('summary')
    @classmethod
    def summary_length_check(cls, v: str) -> str:
        if len(v) > 200:
            raise ValueError('摘要长度不能超过200字符')
        return v

    @field_validator('keywords')
    @classmethod
    def keywords_count_check(cls, v: List[str]) -> List[str]:
        if len(v) > 20:
            raise ValueError('关键词数量不能超过20个')
        return v


class DailyReport(BaseModel):
    report_date: datetime = Field(default_factory=datetime.now, description="报告生成日期")
    total_news_count: int = Field(..., ge=0, description="当日新闻总数")
    processed_count: int = Field(..., ge=0, description="成功处理数量")
    top_events: List[ProcessedNews] = Field(default_factory=list, description="Top事件列表")
    category_stats: Dict[str, int] = Field(default_factory=dict, description="分类统计")
    sentiment_stats: Dict[str, int] = Field(default_factory=dict, description="情感统计")
    keyword_stats: List[Dict[str, Any]] = Field(default_factory=list, description="关键词统计")
    analysis_content: str = Field(default="", description="AI生成的日报分析内容")
    
    deep_analysis: Dict[str, str] = Field(default_factory=dict, description="深度分析内容")


class CrawlerResult(BaseModel):
    source: str = Field(..., description="数据源名称")
    success: bool = Field(..., description="是否成功")
    news_count: int = Field(default=0, description="抓取的新闻数量")
    error_message: Optional[str] = Field(None, description="错误信息")
    raw_data: List[NewsItem] = Field(default_factory=list, description="原始数据列表")


class AnalysisResult(BaseModel):
    success: bool = Field(..., description="是否成功")
    processed_count: int = Field(default=0, description="成功处理数量")
    failed_count: int = Field(default=0, description="失败数量")
    results: List[ProcessedNews] = Field(default_factory=list, description="处理结果列表")
    errors: List[Dict[str, Any]] = Field(default_factory=list, description="错误详情列表")
