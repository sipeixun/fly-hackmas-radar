# 羊毛/比赛雷达 agent（Freebie & Contest Radar）

跑在 Fly Sprite 上的个人 agent：定时巡查免费游戏与 AI 比赛截止，生成每日简报页，过期条目保留打标下架。

## 做什么
- 抓 Epic 限免：封面 / platform / free / no_card / source
- 比赛种子：prize / ai_allowed / status，未核实留空不填假数据
- 按截止排序，过期保留并打 expired_at，领取状态无公开来源不自动判断
- 输出 briefing.html 简报页与 radar.json

## Connector 用法（保底主路径：GitHub）
Sprite 内经 Sprites GitHub connector gateway 把 radar.json / 简报页提交到公开仓库，
token 不进 Sprite；同时满足 Hack-mas 的 connector 要求与投稿代码链接。
Box 归档为可选冲奖线（$1,500 partner prize），专用账号等确认，冒绑卡就停。

## 本地运行
python3 radar.py   # 生成 briefing.html 与 radar.json

## Sprite 部署（账号开通后）
1. 建 Sprite，放入本目录文件
2. 接 GitHub connector，定时运行 radar.py 并提交产物到公开仓库
3. 录 demo，在 X/Bluesky/LinkedIn/Reddit 之一发帖 tag @flydotio
4. 提交代码链接 + demo + 说明；内部死线 2026-12-31 23:59（北京时间），官方截止标注有歧义
