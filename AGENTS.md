# music 项目代理说明

## 项目目标
实现一个音乐推荐 MVP：
1. 先爬取网易云音乐各类 Top 榜单，数据越多越好（能 Top500 不 Top50）。
2. 后续基于榜单数据 + 用户喜好列表，用 AI 做新歌推荐。

## 目录结构
```
music/
├── src/
│   └── crawlers/          # 爬虫代码
├── tests/                 # 测试
├── output/                # 爬取结果、推荐结果
├── knowledge/             # 踩坑记录、接口发现
├── tutorial/              # 教学文档
├── AGENTS.md              # 本文件
├── README.md              # 项目说明
└── pyproject.toml         # uv 环境配置
```

## 工作约定
- Python 用 uv 管理环境，禁止 `pip install` / `uv venv`。
- 爬虫数据统一输出到 `output/`，按榜单分子目录或文件。
- 大于 400 行的代码拆分；被使用超过 3 次的逻辑抽到 `utils/`。
- 变量、文件、文件夹命名统一 snake_case。
- 默认不写注释，只解释 WHY。
