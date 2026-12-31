#!/usr/bin/env python3
"""羊毛/比赛雷达 agent:抓 Epic 限免 + 比赛截止清单 -> 字段规范化 -> 去重排序 -> 简报页+JSON。
字段规范(与 sisi3 简报页视觉规范对齐):
title/kind/platform/cover/deadline/free/no_card/prize/ai_allowed/status/source/url/days_left/expired_at/delisted
未核实字段留空(None)不填假数据;领取状态无公开自动来源,不做自动判断。"""
import json, urllib.request, datetime, html, pathlib
TZ = datetime.timezone(datetime.timedelta(hours=8))
now = datetime.datetime.now(TZ)

def epic_free():
    url = "https://store-site-backend-static.ak.epicgames.com/freeGamesPromotions?locale=zh-CN&country=CN&allowCountries=CN"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = json.load(urllib.request.urlopen(req, timeout=15))
        out = []
        for g in data["data"]["Catalog"]["searchStore"]["elements"]:
            promos = (g.get("promotions") or {}).get("promotionalOffers") or []
            cover = None
            for img in g.get("keyImages") or []:
                if img.get("type") in ("OfferImageWide", "DieselStoreFrontWide", "Thumbnail"):
                    cover = img.get("url"); break
            for p in promos:
                for o in p.get("promotionalOffers", []):
                    if o.get("discountSetting", {}).get("discountPercentage") == 0:
                        out.append({"title": g["title"], "kind": "限免游戏", "platform": "Epic",
                                    "cover": cover, "deadline": o["endDate"],
                                    "free": True, "no_card": True, "prize": None,
                                    "ai_allowed": None, "status": None,
                                    "source": "Epic freeGamesPromotions API",
                                    "url": "https://store.epicgames.com/zh-CN/free-games"})
        return out
    except Exception as e:
        return [{"title": f"Epic 抓取失败({e})", "kind": "限免游戏", "platform": "Epic",
                 "cover": None, "deadline": "", "free": None, "no_card": None,
                 "prize": None, "ai_allowed": None, "status": None,
                 "source": "Epic freeGamesPromotions API", "url": ""}]

COMPETITIONS = [
    {"title": "Fly.io Hack-mas 羊毛/比赛雷达", "kind": "AI比赛", "platform": "Fly.io", "cover": None,
     "deadline": "2026-12-31T23:59:00+08:00", "free": True, "no_card": True,
     "prize": "$2,500/$1,500/$1,000", "ai_allowed": True, "status": "已拍板概念·官方截止有歧义,内部按12-31北京时间死线",
     "source": "fly.io/hackmas", "url": "https://fly.io/hackmas/"},
    {"title": "盐城 OPC 一人成军·OPC AI 班子", "kind": "AI比赛", "platform": None, "cover": None,
     "deadline": "2027-01-10T18:00:00+08:00", "free": True, "no_card": None,
     "prize": None, "ai_allowed": None, "status": None, "source": "种子清单", "url": ""},
    {"title": "Kaggle Name That LLM", "kind": "AI比赛", "platform": "Kaggle", "cover": None,
     "deadline": "2027-01-13T23:59:00+08:00", "free": True, "no_card": None,
     "prize": None, "ai_allowed": None, "status": None, "source": "种子清单", "url": ""},
    {"title": "Zindi TelcoRetrieve", "kind": "AI比赛", "platform": "Zindi", "cover": None,
     "deadline": "2027-01-13T23:59:00+08:00", "free": True, "no_card": None,
     "prize": None, "ai_allowed": None, "status": None, "source": "种子清单", "url": ""},
    {"title": "Twilio Voice AI Hackathon", "kind": "AI比赛", "platform": "Devpost", "cover": None,
     "deadline": "2027-01-25T23:59:00-08:00", "free": True, "no_card": None,
     "prize": "$30,000", "ai_allowed": None, "status": "已报名·账号已解封", "source": "种子清单", "url": ""},
    {"title": "Kaggle Santa 2026", "kind": "AI比赛", "platform": "Kaggle", "cover": None,
     "deadline": "2027-01-28T23:59:00+08:00", "free": True, "no_card": None,
     "prize": "$50,000", "ai_allowed": None, "status": "已提交", "source": "种子清单", "url": ""},
    {"title": "Speed Demon II BT Racing #5612", "kind": "AI比赛", "platform": None, "cover": None,
     "deadline": "2027-01-30T01:00:00+08:00", "free": True, "no_card": None,
     "prize": "$2,000", "ai_allowed": True, "status": "已报名", "source": "种子清单", "url": ""},
]

def parse(d):
    try: return datetime.datetime.fromisoformat(d.replace("Z", "+00:00"))
    except Exception: return None

items, seen = [], set()
for it in epic_free() + COMPETITIONS:
    key = it["title"].strip().lower() + "|" + (it["deadline"] or "")[:10]
    if key in seen: continue
    seen.add(key)
    dl = parse(it["deadline"])
    it["days_left"] = (dl - now).days if dl else None
    it["expired_at"] = it["deadline"] if (dl and dl < now) else None
    it["delisted"] = bool(dl and dl < now)
    items.append(it)
items.sort(key=lambda x: (x["delisted"], parse(x["deadline"]) or now + datetime.timedelta(days=999)))

active = [i for i in items if not i["delisted"]]
rows = "".join(
    f"<tr><td>{html.escape(i['kind'])}</td><td>{html.escape(i['title'])}</td>"
    f"<td>{i['days_left'] if i['days_left'] is not None else '-'} 天</td>"
    f"<td>{'免费' if i['free'] else ''}{'·无绑卡' if i['no_card'] else ''}</td></tr>" for i in active)
page = f"""<!doctype html><meta charset=utf-8><title>羊毛/比赛雷达</title>
<style>body{{font-family:system-ui;max-width:760px;margin:40px auto;padding:0 16px}}
table{{width:100%;border-collapse:collapse}}td,th{{padding:8px;border-bottom:1px solid #ddd;text-align:left}}</style>
<h1>羊毛 / 比赛雷达</h1><p>生成于 {now:%Y-%m-%d %H:%M}（北京时间）· 按截止排序 · 已去重 · 过期保留标记下架</p>
<table><tr><th>类型</th><th>名称</th><th>剩余</th><th>成本</th></tr>{rows}</table>"""
here = pathlib.Path(__file__).parent
(here / "briefing.html").write_text(page, encoding="utf-8")
(here / "radar.json").write_text(json.dumps({"generated": str(now), "items": items},
                                            ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({"generated": str(now), "count": len(items), "active": len(active),
                  "fields": list(items[0].keys()) if items else []}, ensure_ascii=False))
