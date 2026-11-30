# 📚 笔试面试题汇总 - Brutalist Pixel

> 复古像素游戏 CRT 美学 + 粗野主义设计的静态题库网站。

本网站收录 **Python、爬虫、FastAPI** 高频笔试与面试题，共 **176 道**，支持关键词搜索、分类筛选与详情查看。

## 🎨 设计风格

基于 `Brutalist-Pixel-设计说明.md` 重构：

- **CRT 终端质感**：近黑背景 `#050505`、扫描线覆盖层、8px 像素网格
- **粗野结构**：3px 纯白硬边框、零圆角、6–8px 硬偏移阴影
- **像素语言**：Press Start 2P 像素字体 + Space Mono 等宽字体、step-end 过渡
- **霓虹绿交互**：`#22c55e` 是唯一的交互语言，hover 变绿并产生辉光
- **明暗主题**：默认 CRT 深色终端，可切换纸白亮色，偏好保存在 `localStorage`

## 📁 项目结构

```
源码/
├── index.html              # 首页（Nav / Marquee / Hero / Problem / Features / Tech / Demo / CTA / 题库）
├── python.html             # Python 专题（156 道）
├── crawler.html            # 爬虫专题（10 道）
├── detail.html             # 题目详情（按 id 从 data/questions.json 加载）
├── css/
│   └── style.css           # Brutalist Pixel 设计系统
├── js/
│   └── main.js             # 主题切换、搜索、筛选、列表渲染
├── data/
│   └── questions.json      # 题目数据（176 道）
├── extract_questions.py    # 从「资源」目录 HTML 提取题目的脚本
└── README.md
```

## 🚀 本地预览

```bash
cd 源码
python -m http.server 8000
# 打开 http://localhost:8000
```

注意：页面通过 `fetch('data/questions.json')` 加载题库，需用 HTTP 服务访问，直接双击 HTML 会因浏览器安全策略无法加载数据。

## 🌐 部署到 GitHub Pages

1. 在 GitHub 创建仓库（个人站点可命名为 `<用户名>.github.io`）
2. 上传 `源码/` 目录下的全部内容
3. 仓库 Settings → Pages → Source 选择 `Deploy from a branch`
4. Branch 选 `main`，文件夹选 `/ (root)`，保存
5. 访问 `https://<用户名>.github.io/<仓库名>/`

## 📊 题目统计

| 分类 | 数量 | 来源 |
|------|------|------|
| Python | 156 | CSDN 120 道笔试题汇总 + 100 道八股文系列 |
| FastAPI | 10 | CSDN FastAPI 面试题 |
| 爬虫 | 10 | 反反爬 / Scrapy / 动态加载 / 代理 IP 等 |
| **合计** | **176** | |

## 🔄 重新提取题目

```bash
cd 源码
python extract_questions.py
```

脚本会读取上级 `资源/` 目录中的 HTML 文件，提取题目与答案并写入 `data/questions.json`。
答案提取以「下一个 h3/h4 标题」为结束边界，避免多题答案串联。

## 🧩 主要交互

| 功能 | 说明 |
|------|------|
| 搜索 | 按标题 / 答案 / 来源实时过滤 |
| 筛选 | 全部 / Python / 爬虫 / FastAPI，显示结果计数 |
| 详情 | 点击题目进入 `detail.html?id=<id>`，显示完整参考答案 |
| 主题 | 导航栏按钮切换深 / 亮色，`localStorage` 持久化 |

---

<p align="center"><b>祝面试顺利，Offer 拿到手软！🎉</b></p>
