# 网易云音乐榜单接口踩坑记录

## 公开 API（无需加密）

`https://music.163.com/api/playlist/detail?id={playlist_id}`
- GET 请求，无需加密参数。
- 可直接拿到榜单歌单的全部 tracks，字段包含歌曲、歌手、专辑、时长、封面等。
- 限制：部分榜单会返回 `code: -447`，表示该资源对匿名接口不可用，需要走 weapi。

`https://music.163.com/api/toplist`
- 返回网易云所有榜单元信息，用于生成 `config/charts.json`。

`https://music.163.com/api/toplist/artist?type={1|2|3|4}`
- 歌手榜接口。
- `type`: 1 华语、2 欧美、3 韩国、4 日本。
- 无需加密。

## weapi 加密接口（fallback）

当公开接口返回 `-447` 时，切到：
`https://music.163.com/weapi/v6/playlist/detail`

需要 post 加密参数：
- `params`: AES-CBC 两次加密后的 base64
- `encSecKey`: RSA 加密后的随机密钥

实现见 `src/crawlers/netease_crypto.py`。

关键参数：
- 第一次 AES key: `0CoJUm6Qyw8W8jud`
- 第二次 AES key: 16 位随机字符
- IV: `0102030405060708`
- RSA 公钥指数: `010001`
- RSA modulus: 固定长字符串（见代码）

## 数据量说明

网易对每个榜单返回的上限不同，程序不硬截断，拿到多少存多少：
- 飙升榜、新歌榜、ACG 榜等：100 首
- 热歌榜、欧美热歌榜：200 首
- 电音榜、中文说唱榜、欧美 R&B 榜：50 首
- 小语种/细分榜（日语、俄语、泰语、国风、摇滚等）：10 首
- 歌手榜：100 位歌手

## 遇到的错误码

- `-447`: 资源不可用，需要走 weapi 或登录。已用 weapi fallback 解决。
- `200`: 成功。

## 反爬与频率

- 请求间隔 0.5 秒，weapi 失败时指数退避重试 3 次。
- 目前未遇到 IP 封禁，保持礼貌频率即可。

## 配置化设计

`config/charts.json` 定义榜单列表，字段：
- `id`: 歌单 ID 或歌手榜 type
- `name`: 配置名
- `description`: 描述
- `update_frequency`: 更新频率（参考）
- `type`: `playlist` 或 `artist`

新增榜单只需在配置里追加一条，无需改代码。
