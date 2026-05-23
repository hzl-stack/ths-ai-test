import asyncio
import argparse
import sys
from pathlib import Path

# 添加项目路径到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from src.crawler import create_crawlers
from src.utils import setup_logging

logger = setup_logging("main")

async def main():
    parser = argparse.ArgumentParser(description='AI舆情分析日报系统')
    parser.add_argument('--crawl', action='store_true', help='执行数据抓取')
    parser.add_argument('--clean', action='store_true', help='执行数据清洗')
    parser.add_argument('--analyze', action='store_true', help='执行AI分析')
    parser.add_argument('--report', action='store_true', help='生成日报')
    parser.add_argument('--all', action='store_true', help='执行完整流程')
    
    args = parser.parse_args()
    
    if args.all:
        args.crawl = True
        args.clean = True
        args.analyze = True
        args.report = True
    
    if args.crawl:
        logger.info("开始数据抓取...")
        try:
            crawler_manager = create_crawlers()
            results = await crawler_manager.crawl_all()
            
            for result in results:
                if result.success:
                    logger.info(f"✅ {result.source}: 成功抓取 {result.news_count} 条新闻")
                else:
                    logger.error(f"❌ {result.source}: 抓取失败 - {result.error_message}")
        except Exception as e:
            logger.error(f"抓取过程发生错误: {e}")
    
    if args.clean:
        logger.info("开始数据清洗...")
        try:
            from src.cleaner import DataCleaner
            cleaner = DataCleaner()
            cleaner.clean_all()
            logger.info("✅ 数据清洗完成")
        except Exception as e:
            logger.error(f"清洗过程发生错误: {e}")
    
    if args.analyze:
        logger.info("开始AI分析...")
        try:
            from src.analyzer import NewsAnalyzer
            analyzer = NewsAnalyzer()
            analyzer.process_all()
            logger.info("✅ AI分析完成")
        except Exception as e:
            logger.error(f"分析过程发生错误: {e}")
    
    if args.report:
        logger.info("开始生成日报...")
        try:
            from src.reporter import DailyReporter
            reporter = DailyReporter()
            reporter.generate_report()
            logger.info("✅ 日报生成完成")
        except Exception as e:
            logger.error(f"报告生成发生错误: {e}")
    
    logger.info("任务完成")

if __name__ == "__main__":
    asyncio.run(main())
