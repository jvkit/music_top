# music

音乐推荐 MVP：先爬取网易云音乐榜单，再基于用户喜好做新歌推荐。

## 环境

- Python 3.10+
- uv（已全局安装）

安装依赖：

```bash
uv sync
```

## 运行爬虫

一键爬取配置中的所有榜单：

```bash
uv run python -m src.crawlers.cli
```

结果保存在 `output/` 目录，每个榜单一个 JSON，同时生成汇总文件 `netease_all_charts_{日期}.json`。

### CLI 参数

```bash
uv run python -m src.crawlers.cli --config config/charts.json --output output/
uv run python -m src.crawlers.cli --chart 飙升榜 --limit 500
uv run python -m src.crawlers.cli --force
```

- `--config`: 榜单配置文件路径，默认 `config/charts.json`
- `--output`: 输出目录，默认 `output/`
- `--chart`: 只爬取指定榜单名称
- `--limit`: 限制每个榜单返回的歌曲数量
- `--force`: 强制重新爬取，不跳过今日已存在的文件

## 配置榜单

编辑 `config/charts.json` 即可新增、删除或修改榜单。示例条目：

```json
{
  "id": 19723756,
  "name": "飙升榜",
  "description": "云音乐中每天热度上升最快的100首单曲",
  "update_frequency": "每天更新",
  "type": "playlist"
}
```

- `type`: `playlist` 表示歌单榜，`artist` 表示歌手榜
- `id`: 歌单 ID 或歌手榜地区 type（1 华语、2 欧美、3 韩国、4 日本）

## 运行测试

```bash
uv run python -m pytest tests/
```

## 目录结构

```
music/
├── config/charts.json     # 榜单配置
├── src/crawlers/          # 爬虫代码
├── utils/                 # 通用工具
├── tests/                 # 测试
├── output/                # 爬取结果
├── knowledge/             # 接口踩坑记录
└── pyproject.toml         # uv 配置
```
