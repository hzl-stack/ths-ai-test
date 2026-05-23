import os
import sys
import json
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

from src.analyzer import GLMAnalyzer
from src.utils import load_json, save_json

def main():
    analyzer = GLMAnalyzer()

    # 加载清洗后的数据
    data = load_json('data/processed/cleaned_20260523_141630.json')
    if not data:
        print("No data found")
        return

    print(f"待处理数据条数: {len(data)}")

    results = []
    errors = []

    for i, item in enumerate(data):
        print(f"处理 {i+1}/{len(data)}: {item['title'][:40]}...")
        try:
            processed = analyzer._analyze_item(item)
            if processed:
                results.append(processed)
                print(f"  ✅ 成功")
            else:
                errors.append({"index": i, "error": "分析返回None"})
                print(f"  ❌ 失败")
        except Exception as e:
            errors.append({"index": i, "error": str(e)})
            print(f"  ❌ 错误: {e}")

    print(f"\n处理完成: 成功 {len(results)} 条, 失败 {len(errors)} 条")

    # 保存分析结果
    result_data = {
        'analyzed_at': datetime.now().isoformat(),
        'total_count': len(data),
        'success_count': len(results),
        'failed_count': len(errors),
        'results': [r.dict() for r in results],
        'errors': errors
    }

    output_path = f"output/analyzed_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    save_json(result_data, output_path)
    print(f"分析结果已保存到: {output_path}")

if __name__ == "__main__":
    main()
