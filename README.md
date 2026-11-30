# 📚 笔试面试题汇总 - GitHub Pages 静态网站

本网站收录 Python、爬虫、FastAPI 等高频笔试和面试题，涵盖基础知识、进阶技巧与实战案例，助力面试备考。

## 🌐 在线预览

部署到 GitHub Pages 后，访问：`https://<你的用户名>.github.io/<仓库名>/`

## 📁 项目结构

```
├── index.html              # 首页（分类导航 + 全部题目列表）
├── python.html             # Python 面试题页面
├── crawler.html            # 爬虫面试题页面
├── detail.html             # 题目详情页
├── css/
│   └── style.css           # 样式表
├── js/
│   └── main.js             # 交互脚本（搜索、筛选、渲染）
├── data/
│   └── questions.json      # 题目数据（从资源文件提取）
├── extract_questions.py    # 题目提取脚本
└── README.md               # 项目说明
```

## 🚀 快速开始

### 方法一：本地预览

直接用浏览器打开 `index.html` 即可查看效果：

```bash
# 使用任意 HTTP 服务器（推荐）
python -m http.server 8000

# 然后访问 http://localhost:8000
```

### 方法二：部署到 GitHub Pages

1. **创建仓库**
   - 在 GitHub 上创建一个名为 `<你的用户名>.github.io` 的仓库（个人站点）
   - 或者创建任意名称的仓库（项目站点）

2. **上传代码**
   ```bash
   git init
   git add .
   git commit -m "初始化笔试面试题汇总网站"
   git remote add origin https://github.com/你的用户名/仓库名.git
   git push -u origin main
   ```

3. **启用 GitHub Pages**
   - 进入仓库 Settings → Pages
   - Source 选择 `Deploy from a branch`
   - Branch 选择 `main` / `master`，文件夹选择 `/ (root)`
   - 点击 Save

4. **访问站点**
   几分钟后即可通过 `https://<你的用户名>.github.io/<仓库名>/` 访问

## 🎯 主要功能

| 功能 | 说明 |
|------|------|
| 分类浏览 | 按 Python / 爬虫 / FastAPI 分类查看题目 |
| 关键词搜索 | 支持按题目标题、答案、来源搜索 |
| 题目详情 | 点击题目查看完整参考答案和解析 |
| 响应式设计 | 适配桌面端和移动端浏览 |

## 📊 题目统计

| 分类 | 题目数量 | 来源 |
|------|---------|------|
| Python | 156 道 | CSDN 笔试题汇总、Python八股文系列 |
| FastAPI | 10 道 | CSDN FastAPI 面试题 |
| 爬虫 | 10 道 | 手动整理（反反爬、Scrapy、动态加载等） |
| **合计** | **176 道** | |

## 🔄 更新题目

如需从资源文件重新提取题目：

```bash
python extract_questions.py
```

脚本会扫描 `资源/` 目录下的 HTML 文件，提取题目和答案，生成 `data/questions.json`。

## 📄 许可证

本项目所有内容整理自公开网络资源，仅供个人学习和面试备考使用，请勿用于商业用途。

---

<p align="center">
  <b>祝面试顺利，Offer 拿到手软！🎉</b>
</p>
