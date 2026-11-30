# -*- coding: utf-8 -*-
"""
题库数据清洗脚本
================
在 `data/questions.json` 上做规范化处理，修正多来源抓取带来的问题：

1. 丢弃无关条目：CSDN 侧边栏「推荐阅读」、CSDN 下载推广文案、无答案的空壳条目
2. 按来源重新归类：知乎爬虫 50 题 / cnblogs 爬虫题 → crawler，FastAPI → fastapi，SQL → mysql
3. 去掉标题前的序号（"7. "、"1、"），改为纯题干
4. 清理答案中的 Markdown 代码围栏与「[图片: ...]」残留
5. 修复被 <span> 逐词拆散的代码答案
6. 去重、按顺序重新编号

用法：python normalize_questions.py
"""
import json
import re
from collections import Counter

PATH = 'data/questions.json'

# 来源 → 分类（分类键与前端 data-category 保持一致）
SOURCE_CATEGORY = {
    'Python面试笔试题汇总(CSDN)': 'python',
    'Python的100个面试/笔试高频考点': 'python',
    'FastAPI面试题合集': 'fastapi',
    '2025最新超详细MySQL面试题(CSDN)': 'mysql',
    'SQL面试题(知乎)': 'mysql',
    '100道爬虫面试题': 'crawler',
    '分享50道高频Python爬虫题(知乎)': 'crawler',
    '爬虫面试题合集(cnblogs)': 'crawler',
}

# 整体丢弃的来源
DROP_SOURCES = {'CSDN推荐'}

# 旧分类键 → 新分类键
CATEGORY_ALIAS = {'sql': 'mysql', '推荐阅读': None}

TITLE_PREFIX = re.compile(r'^\s*\d{1,3}\s*[.、．)）:：]\s*')
IMAGE_LINE = re.compile(r'^\s*\[图片[:：].*\]\s*$')
CJK = re.compile(r'[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]')

# 展示顺序：Python → 爬虫 → MySQL → FastAPI
CATEGORY_ORDER = ['python', 'crawler', 'mysql', 'fastapi']


def clean_title(title):
    """去掉题干前的编号。"""
    return TITLE_PREFIX.sub('', (title or '').strip()).strip()


def _is_code_fragment(line):
    """判断是否为被拆碎的代码行（无中文、长度很短）。"""
    text = line.strip()
    if not text or len(text) > 20:
        return False
    return not CJK.search(text)


def _tidy_code(text):
    """整理拼接后的代码行空格。"""
    text = re.sub(r'[ \t]+', ' ', text).strip()
    text = re.sub(r'\s+([,;:)])', r'\1', text)
    text = re.sub(r'\(\s+', '(', text)
    return text


def _merge_code_lines(lines):
    """把被逐词拆开的代码行合并回一行。"""
    out, buffer = [], []

    def flush():
        if buffer:
            out.append(_tidy_code(' '.join(x.strip() for x in buffer)))
            buffer.clear()

    for line in lines:
        if _is_code_fragment(line):
            buffer.append(line)
        else:
            flush()
            out.append(line)
    flush()
    return out


def clean_answer(answer):
    """去掉代码围栏与图片占位行；代码被逐词拆开时重新拼成整段。"""
    lines = []
    for raw in (answer or '').split('\n'):
        line = raw.rstrip()
        stripped = line.strip()
        if stripped.startswith('`' * 3):
            continue
        if IMAGE_LINE.match(stripped):
            continue
        if stripped:
            lines.append(stripped)

    # 代码块特征：绝大多数行都很短（被 <span> 逐词拆开）
    short = sum(1 for line in lines if len(line) <= 20)
    if len(lines) >= 5 and short / len(lines) >= 0.7:
        merged = _tidy_code(' '.join(lines))
        merged = re.sub(r'\s+(SELECT|UPDATE|DELETE|INSERT)\s+', r'\n\1 ', merged)
        merged = re.sub(r'\s+([,)])', r'\1', merged)
        merged = re.sub(r'\(\s+', '(', merged)
        return merged.strip()

    text = '\n'.join(_merge_code_lines(lines))
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


def main():
    with open(PATH, encoding='utf-8') as f:
        raw = json.load(f)
    print('原始条目：', len(raw))

    kept = []
    dropped = Counter()

    for q in raw:
        source = (q.get('source') or '').strip()
        answer = clean_answer(q.get('answer'))

        if source in DROP_SOURCES:
            dropped['推荐阅读/推广来源'] += 1
            continue
        if not answer:
            dropped['无答案条目'] += 1
            continue
        if 'download.csdn.net' in answer:
            dropped['CSDN下载推广'] += 1
            continue

        category = SOURCE_CATEGORY.get(source) or q.get('category') or 'python'
        category = CATEGORY_ALIAS.get(category, category)
        if not category:
            dropped['无法归类'] += 1
            continue

        title = clean_title(q.get('title'))
        if not title:
            dropped['空标题'] += 1
            continue

        kept.append({
            'title': title,
            'answer': answer,
            'category': category,
            'source': source or '未知来源',
        })

    # 去重：同一分类下题干相同视为重复
    seen = set()
    unique = []
    for q in kept:
        key = (q['category'], re.sub(r'\s+', '', q['title']).lower())
        if key in seen:
            dropped['重复题干'] += 1
            continue
        seen.add(key)
        unique.append(q)

    # 重新编号，标签统一为分类名
    for index, q in enumerate(unique, start=1):
        q['id'] = index
        q['tags'] = [q['category']]

    unique.sort(key=lambda x: (CATEGORY_ORDER.index(x['category']) if x['category'] in CATEGORY_ORDER else 99, x['id']))
    for index, q in enumerate(unique, start=1):
        q['id'] = index

    with open(PATH, 'w', encoding='utf-8') as f:
        json.dump(unique, f, ensure_ascii=False, indent=2)

    print('保留条目：', len(unique))
    print('丢弃明细：', dict(dropped))
    print('分类分布：', dict(Counter(q['category'] for q in unique)))


if __name__ == '__main__':
    main()
