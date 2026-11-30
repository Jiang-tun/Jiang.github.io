#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从资源HTML文件中提取面试题数据，生成JSON供网站使用
"""

import re
import json
import os
from html import unescape
from collections import Counter
from bs4 import BeautifulSoup

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RESOURCE_DIR = os.path.join(os.path.dirname(BASE_DIR), "资源")
OUTPUT_DIR = os.path.join(BASE_DIR, "data")

# 定义资源文件映射：文件名 -> 分类
RESOURCE_FILES = {
    # Python类
    "【Python面试笔试题汇总】作为Python新人，这笔试的120道题，你一定要码住！-CSDN博客.html": "python",
    "【Python八股文系列】：100个Python的面试_笔试高频考点-CSDN博客.html": "python",
    "2023最新高级难度Fast API面试题,包含答案。刷题必备！记录一下。_fastapi面试题-CSDN博客.html": "fastapi",
}

# 需要从答案中清理的垃圾文本
CLEANUP_PATTERNS = [
    r'领\d+年VIP',
    r'python\s*运行\d*',
    r'code-language\s*python',
    r'复制',
    r'运行',
    r'btn-code-notes',
    r'data-report-click.*?extra',
    r'mdeditor',
    r'hljs-button',
    r'code-run-btn',
    r'pre-numbering',
    r'opt-box',
    r'\{\s*"spm".*?\}',  # JSON-like data attributes
    r'data-language="python"',
    r'data-idx="\d+"',
    r'<[^>]+>',  # 剩余HTML标签
    r'<!--.*?-->',  # HTML注释
]


def clean_answer_text(text):
    """清理答案文本，去除CSDN页面的垃圾内容"""
    if not text:
        return ""
    
    # 先解码HTML实体
    text = unescape(text)
    
    # 移除已知的垃圾模式
    for pattern in CLEANUP_PATTERNS:
        text = re.sub(pattern, '', text, flags=re.DOTALL | re.IGNORECASE)
    
    # 移除URL-like内容
    text = re.sub(r'https?://\S+', '', text)
    
    # 规范化空白
    text = re.sub(r'\n\s*\n+', '\n', text)  # 多个空行合并
    text = re.sub(r'[ \t]+', ' ', text)  # 多个空格合并
    text = re.sub(r'^\s+|\s+$', '', text, flags=re.MULTILINE)  # 每行首尾空格
    
    # 去掉首尾空白
    text = text.strip()
    
    return text


def clean_title_text(text):
    """清理标题文本"""
    if not text:
        return ""
    text = unescape(text)
    text = re.sub(r'\s+', ' ', text).strip()
    # 移除开头的数字编号（如 "1、"、"1."、"4 、"、"2）"等）
    text = re.sub(r'^\d+\s*[、.．)）]\s*', '', text)
    return text


def extract_answer_after_title(tag, soup):
    """提取标题后面的答案内容（pre、ul、p等标签）"""
    answer_parts = []
    
    for sibling in tag.find_next_siblings():
        # 遇到任何 h3/h4 标题即停止：题目标题本身就是答案的分隔符，
        # 不能依赖"标题文本以数字开头"（编号在清理时可能已被移除）。
        if sibling.name in ['h3', 'h4']:
            break
        
        # 提取 pre 标签中的代码
        if sibling.name == 'pre':
            code = sibling.get_text()
            code = clean_answer_text(code)
            if code and len(code) > 2:
                answer_parts.append(code)
        
        # 提取 ul/ol 列表
        elif sibling.name in ['ul', 'ol']:
            items = []
            for li in sibling.find_all('li', recursive=False):
                item_text = clean_answer_text(li.get_text())
                if item_text:
                    items.append(f"• {item_text}")
            if items:
                answer_parts.append('\n'.join(items))
        
        # 提取 p 段落
        elif sibling.name == 'p':
            p_text = clean_answer_text(sibling.get_text())
            if p_text:
                answer_parts.append(p_text)
        
        # 提取 div 块（过滤太短的）
        elif sibling.name == 'div':
            div_text = clean_answer_text(sibling.get_text())
            if div_text and len(div_text) > 10:
                # 跳过明显的垃圾div
                if not any(skip in div_text for skip in ['领2年VIP', 'btn-code-notes', 'code-language']):
                    answer_parts.append(div_text)
    
    answer = '\n'.join(answer_parts) if answer_parts else ""
    return clean_answer_text(answer)


def parse_html_file(filepath, category, source_name):
    """解析单个HTML文件，提取题目列表"""
    questions = []
    
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
    except Exception as e:
        print(f"  读取文件失败 {filepath}: {e}")
        return questions
    
    soup = BeautifulSoup(content, 'html.parser')
    
    # 查找所有标题标签（h3、h4）
    title_tags = soup.find_all(['h3', 'h4'])
    
    for tag in title_tags:
        title = clean_title_text(tag.get_text())
        
        # 跳过非题目标题
        skip_keywords = ['总结', '福利', '推荐', '相关', '作者', '版权', '点击这里', '领取',
                         'AI开发者', '联合活动', '相关推荐']
        if any(kw in title for kw in skip_keywords) and len(title) < 30:
            continue
        
        if not title or len(title) < 3:
            continue
        
        # 跳过明显不是题目的标题
        if title in ['总结', '文末福利', '相关推荐', '作者介绍']:
            continue
        
        # 提取答案
        answer = extract_answer_after_title(tag, soup)
        
        question = {
            "id": 0,  # 稍后重新分配
            "title": title,
            "answer": answer if answer else "暂无参考答案",
            "category": category,
            "source": source_name,
            "tags": [category]
        }
        
        questions.append(question)
    
    return questions


# 手动补充的爬虫面试题（因为CSDN爬虫HTML文件不存在）
CRAWLER_QUESTIONS = [
    {
        "title": "爬虫中常用的反反爬策略有哪些？",
        "answer": "1. User-Agent伪装：模拟浏览器请求头\n2. 代理IP：通过代理服务器轮换IP地址\n3. Cookies处理：携带有效的会话Cookie\n4. 验证码识别：使用OCR或打码平台\n5. 请求频率控制：设置合理的请求间隔，避免被封禁\n6. 模拟真实用户行为：随机化点击、滚动等操作",
        "category": "crawler",
        "source": "爬虫面试题宝典",
        "tags": ["反反爬", "进阶"]
    },
    {
        "title": "Scrapy框架的核心组件有哪些？",
        "answer": "Scrapy的核心组件包括：\n• 引擎(Engine)：控制整个数据流转\n• 调度器(Scheduler)：管理待抓取的URL队列\n• 下载器(Downloader)：下载网页内容\n• 爬虫(Spider)：解析响应，提取数据和新URL\n• 项目管道(Item Pipeline)：处理提取的数据（清洗、存储）\n• 下载中间件(DM)：在引擎和下载器之间处理请求/响应\n• 爬虫中间件(SM)：在引擎和爬虫之间处理响应",
        "category": "crawler",
        "source": "Scrapy面试题",
        "tags": ["Scrapy", "框架"]
    },
    {
        "title": "爬虫中如何处理动态加载的数据？",
        "answer": "处理动态加载数据的方法：\n1. 使用Selenium/Playwright模拟浏览器渲染JavaScript\n2. 分析网络请求，直接调用后端API接口\n3. 使用Pyppeteer（无头Chrome）\n4. 研究加密参数和签名算法，模拟前端请求\n5. 使用浏览器自动化工具结合代理IP",
        "category": "crawler",
        "source": "爬虫进阶面试题",
        "tags": ["动态加载", "进阶", "Selenium"]
    },
    {
        "title": "requests库和urllib库的区别是什么？",
        "answer": "requests是第三方库，使用更简单：\n• API设计更人性化，代码更简洁\n• 原生支持会话(Session)保持Cookies\n• 自动处理内容压缩\n• 更友好的异常处理\n• 支持国际化域名和URL\n\nurllib是Python标准库：\n• 无需安装，内置可用\n• 功能较基础，代码较冗长\n• 需要手动处理许多细节",
        "category": "crawler",
        "source": "Python爬虫基础",
        "tags": ["requests", "urllib", "基础"]
    },
    {
        "title": "如何防止爬虫被目标网站封禁IP？",
        "answer": "防止IP被封禁的方法：\n1. 使用代理IP池，定期更换IP\n2. 控制请求频率，设置合理的download_delay\n3. 随机化请求间隔，模拟人工行为\n4. 正确设置请求头(User-Agent, Referer等)\n5. 避免在短时间内大量请求同一域名\n6. 处理好Cookies和会话状态\n7. 遇到429/403等状态码时进行退避重试",
        "category": "crawler",
        "source": "爬虫反反爬面试题",
        "tags": ["代理IP", "反封禁", "进阶"]
    },
    {
        "title": "Python中实现异步爬虫的常用库有哪些？",
        "answer": "Python异步爬虫常用库：\n• asyncio：Python标准库，异步IO基础\n• aiohttp：基于asyncio的异步HTTP客户端\n• httpx：支持同步和异步，功能类似requests\n• scrapy-playwright：Scrapy与Playwright集成\n• grequests：gevent + requests的异步方案\n\n异步爬虫可大幅提升并发请求能力，适合大规模数据抓取。",
        "category": "crawler",
        "source": "异步爬虫面试题",
        "tags": ["异步", "aiohttp", "asyncio"]
    },
    {
        "title": "XPath和CSS选择器在爬虫中的区别？",
        "answer": "XPath：\n• 功能更强大，支持向上导航(父节点)\n• 可根据文本内容定位元素\n• 语法较复杂，学习成本高\n\nCSS选择器：\n• 语法简洁，前端开发更熟悉\n• 性能通常略好于XPath\n• 只能向下导航，无法根据文本定位\n\n爬虫中两者常混合使用，根据场景选择。",
        "category": "crawler",
        "source": "爬虫数据解析面试题",
        "tags": ["XPath", "CSS选择器", "解析"]
    },
    {
        "title": "验证码识别在爬虫中如何处理？",
        "answer": "验证码处理方案：\n1. 简单图形验证码：使用PIL+Tesseract OCR识别\n2. 复杂验证码：使用打码平台(如超级鹰、云码)\n3. 滑块验证码：模拟轨迹，计算滑块移动距离\n4. 点选验证码：识别图片中的特定元素\n5. 极验/Geetest等高级验证码：需要分析前端JS加密逻辑\n6. 尽量避免频繁触发验证码，通过控制请求频率降低出现概率",
        "category": "crawler",
        "source": "爬虫验证码处理面试题",
        "tags": ["验证码", "OCR", "反反爬"]
    },
    {
        "title": "Scrapy中的Item Pipeline有什么作用？",
        "answer": "Item Pipeline是Scrapy处理提取数据的组件，主要作用：\n• 数据清洗：去除HTML标签、空格、特殊字符\n• 数据验证：检查字段是否完整、格式是否正确\n• 数据去重：基于指定字段过滤重复数据\n• 数据存储：保存到MySQL、MongoDB、Redis、文件等\n• 数据导出：导出为CSV、JSON、XML等格式\n\nPipeline中的process_item方法是核心处理入口。",
        "category": "crawler",
        "source": "Scrapy框架面试题",
        "tags": ["Scrapy", "Pipeline", "存储"]
    },
    {
        "title": "爬虫中如何处理分页数据？",
        "answer": "处理分页数据的方法：\n1. URL参数分页：修改page/offset参数，循环请求\n2. 翻页按钮分页：解析下一页链接，递归跟进\n3. AJAX分页：分析异步加载接口，直接请求API\n4. 无限滚动分页：模拟滚动或调用加载更多接口\n5. 游标分页：使用游标(cursor)参数进行分页查询\n\n需设置最大页数或终止条件，避免无限循环。",
        "category": "crawler",
        "source": "爬虫分页处理面试题",
        "tags": ["分页", "爬虫基础"]
    },
]

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    all_questions = []
    global_id = 1
    
    for filename, category in RESOURCE_FILES.items():
        filepath = os.path.join(RESOURCE_DIR, filename)
        
        if not os.path.exists(filepath):
            print(f"跳过（文件不存在）: {filename}")
            continue
        
        print(f"正在处理: {filename} (分类: {category})")
        
        source_map = {
            "【Python面试笔试题汇总】作为Python新人，这笔试的120道题，你一定要码住！-CSDN博客.html": "Python面试笔试题汇总(CSDN)",
            "【Python八股文系列】：100个Python的面试_笔试高频考点-CSDN博客.html": "Python八股文系列(CSDN)",
            "2023最新高级难度Fast API面试题,包含答案。刷题必备！记录一下。_fastapi面试题-CSDN博客.html": "FastAPI面试题(CSDN)",
        }
        source_name = source_map.get(filename, category)
        
        questions = parse_html_file(filepath, category, source_name)
        
        for q in questions:
            q['id'] = global_id
            global_id += 1
        
        all_questions.extend(questions)
        print(f"  提取到 {len(questions)} 道题目")
    
    # 添加手动补充的爬虫题目
    print(f"\n正在添加 {len(CRAWLER_QUESTIONS)} 道手动补充的爬虫题目...")
    for q in CRAWLER_QUESTIONS:
        q['id'] = global_id
        global_id += 1
        all_questions.append(q)
    
    # 保存JSON
    output_file = os.path.join(OUTPUT_DIR, 'questions.json')
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_questions, f, ensure_ascii=False, indent=2)
    
    print(f"\n总计提取 {len(all_questions)} 道题目")
    print(f"已保存到: {output_file}")
    
    cat_counts = Counter(q['category'] for q in all_questions)
    print("\n分类统计:")
    for cat, count in cat_counts.items():
        print(f"  {cat}: {count} 道")


if __name__ == '__main__':
    main()