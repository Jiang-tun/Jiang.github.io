# 📚 笔试面试题汇总 - Brutalist Pixel

> 复古像素游戏 CRT 美学 + 粗野主义设计的静态题库网站。

收录 **Python、爬虫、MySQL、FastAPI** 高频笔试与面试题共 **399 道**，支持关键词搜索、分类筛选与详情查看。

## 🎨 设计风格

依据 `Brutalist-Pixel-设计说明.md` 实现：

- **CRT 终端质感**：近黑背景 `#050505`、扫描线覆盖层、8px 像素网格
- **粗野结构**：3px 纯白硬边框、零圆角、6–8px 硬偏移阴影
- **像素语言**：Press Start 2P 像素字体 + Space Mono 等宽字体、`step-end` 过渡
- **霓虹绿交互**：`#22c55e` 作为唯一交互语言，hover 变绿并产生辉光
- **明暗主题**：默认 CRT 深色终端，可切换纸白亮色，偏好保存在 `localStorage`

## 📁 项目结构

```
源码/
├── index.html                  # 首页（Nav / Marquee / Hero / Problem / Features / Tech / Demo / CTA / 题库）
├── python.html                 # Python 专题（156 道）
├── crawler.html                # 爬虫专题（125 道）
├── mysql.html                  # MySQL 专题（108 道）
├── detail.html                 # 题目详情（按 id 从 data/questions.json 加载）
├── 404.html                    # GitHub Pages 自定义 404
├── css/
│   └── style.css               # Brutalist Pixel 设计系统
├── js/
│   └── main.js                 # 主题切换、搜索、筛选、列表渲染
├── data/
│   └── questions.json          # 题库数据（399 道）
├── extract_questions.py        # 从「资源」目录 HTML 提取题目
├── normalize_questions.py      # 清洗题库：归类、去重、去噪、重新编号
└── README.md
```

## 🚀 本地预览

```bash
cd 源码
python -m http.server 8000
# 打开 http://localhost:8000
```

页面通过 `fetch('data/questions.json')` 加载题库，需用 HTTP 服务访问；直接双击 HTML 会被浏览器安全策略拦截。

## 🌐 部署到 GitHub Pages

1. 在 GitHub 新建仓库（个人站点需命名为 `<用户名>.github.io`）
2. 上传 `源码/` 目录内的全部内容到仓库根目录
3. 仓库 **Settings → Pages → Source** 选择 `Deploy from a branch`
4. Branch 选 `main`，目录选 `/ (root)`，保存
5. 等待构建完成后访问 `https://<用户名>.github.io/<仓库名>/`

仓库根目录带 `404.html` 时，GitHub Pages 会自动用它接管 404 页面。

## 📊 题目统计

| 分类 | 数量 | 来源 |
|------|------|------|
| Python | 156 | 《Python的100个面试/笔试高频考点》98 道 + 《Python面试笔试题汇总》58 道 |
| 爬虫 | 125 | 《100道爬虫面试题》64 道 + 《分享50道高频Python爬虫题》48 道 + cnblogs 爬虫题 13 道 |
| MySQL | 108 | 《2025最新超详细MySQL面试题》80 道 + 知乎《常见的SQL笔试题》28 道 |
| FastAPI | 10 | 《FastAPI 面试题合集》10 道 |
| **合计** | **399** | |

## 🔄 更新题库

```bash
cd 源码
python extract_questions.py      # 从 ../资源 的 HTML 中提取
python normalize_questions.py    # 归类、去重、清理格式、重新编号
```

`normalize_questions.py` 负责收尾：

- 丢弃侧边栏「推荐阅读」、CSDN 下载推广、无答案的空壳条目
- 按来源重新归类（知乎爬虫题 → 爬虫，SQL 题 → MySQL，FastAPI → FastAPI）
- 去掉题干前的序号，清理代码围栏与图片占位
- 修复被 `<span>` 逐词拆散的代码答案，按语句重新断行
- 去重并按「Python → 爬虫 → MySQL → FastAPI」重新编号

## 🧩 主要交互

| 功能 | 说明 |
|------|------|
| 搜索 | 按标题 / 答案 / 来源实时过滤，无需回车 |
| 筛选 | 全部 / Python / 爬虫 / MySQL / FastAPI，实时显示结果数 |
| 详情 | 点击题目进入 `detail.html?id=<id>`，显示完整参考答案与来源 |
| 主题 | 导航栏按钮切换深 / 亮色，`localStorage` 持久化 |

---

<p align="center"><b>祝面试顺利，Offer 拿到手软！🎉</b></p>
