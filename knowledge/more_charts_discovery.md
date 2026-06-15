# 网易云音乐更多官方榜单挖掘记录

## 挖掘方法

- 调用网易云音乐官方榜单枚举接口：
  - `GET https://music.163.com/api/toplist`
  - `GET https://music.163.com/api/toplist/detail`
- 接口返回当前全部 62 个官方歌曲榜元信息。
- 与项目 `config/charts.json` 中已有榜单去重后，得到 **34 个新增官方歌曲榜**。

## 目标类别覆盖情况

| 目标类别 | 覆盖情况 |
|---|---|
| DJ / 电子舞曲 / EDM | 中文慢摇DJ榜、Beatport 全球电子舞曲榜、喜力®星电音派对潮音榜、BEAT 排行榜 |
| 纯音乐 / 轻音乐 / 器乐 | 官方 `/api/toplist` 中无专门榜单 |
| 钢琴 / 吉他 / 古典器乐 | 仅已有网易云古典榜，无钢琴/吉他独立榜 |
| 治愈 / 助眠 / 工作学习 / 场景音乐 | 官方 `/api/toplist` 中无专门榜单 |
| 黑胶 VIP / 会员 | 黑胶 VIP 爱听榜、黑胶 VIP 新歌榜、黑胶 VIP 热歌榜、黑胶 VIP 爱搜榜、黑胶 VIP 限免榜 |
| 开车 / 运动 / 派对 | 开车：特斯拉/理想/比亚迪/蔚来/极氪/昊铂/埃安/吉利车友爱听榜；派对：蛋仔派对听歌榜、喜力®星电音派对潮音榜；运动：未找到 |
| 其他官方歌曲榜 | 潮流风向榜、音乐合伙人系列、UK 榜、Billboard 榜、KTV 唛榜、Oricon 榜、NRJ 榜、俄罗斯 top hit 榜、星云榜、LOOK 直播歌曲榜、赏音榜、乐夏榜 |

## 未找到的类别说明

- **纯音乐 / 轻音乐 / 器乐**：网易云官方榜单接口未返回该类目。
- **钢琴 / 吉他**：仅有“网易云古典榜”，未发现独立榜。
- **治愈 / 助眠 / 工作学习 / 场景音乐**：多以官方歌单形式存在，未进入官方排行榜体系。
- **运动榜**：官方榜单接口未返回。

## 参考接口

```text
GET https://music.163.com/api/toplist
GET https://music.163.com/api/toplist/detail
GET https://music.163.com/api/playlist/detail?id={playlist_id}
```
