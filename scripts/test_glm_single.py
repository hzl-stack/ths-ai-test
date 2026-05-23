import os
import sys
import json
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

from src.analyzer import GLMAnalyzer
from src.utils import load_json

analyzer = GLMAnalyzer()

# 加载清洗后的数据
data = load_json('data/processed/cleaned_20260523_141630.json')
if not data:
    print("No data found")
    sys.exit(1)

# 只处理前2条
test_data = data[:2]
print(f"Processing {len(test_data)} items...")

results = analyzer._analyze_batch(test_data)
print(f"Results: {len(results)}")

for r in results:
    print(f"\nTitle: {r.original.title}")
    print(f"Summary: {r.summary}")
    print(f"Category: {r.category.value}")
    print(f"Sentiment: {r.sentiment.value}")
    print(f"Importance: {r.importance}")
