"""Render the current issue for both mobile browsers and HTML email clients."""
from html import escape
from urllib.parse import urlsplit

SITE = "https://elan.lidesheng.art"
FONT = "Arial,'PingFang SC','Microsoft YaHei',sans-serif"


def link(label, url):
    if urlsplit(url).scheme != "https":
        raise ValueError("Weekly links must use HTTPS")
    return f'<a style="color:#44403b;text-decoration:underline" href="{escape(url)}">{escape(label)}</a>'


def photo_card(note, original):
    src = original["url"]
    if urlsplit(src).scheme != "https":
        raise ValueError("Weekly photographs must use HTTPS")
    label = original.get("label") or original["alt"]
    source = original.get("gallery") or original["sourceUrl"]
    attribution = link(original["credit"], source)
    if original.get("licenseUrl"):
        attribution += " · " + link(original["license"], original["licenseUrl"])
    return f'''<td width="50%" valign="top" style="padding:0 4px 14px">
<img src="{escape(src)}" alt="{escape(label)}" width="292" style="display:block;width:100%;max-width:100%;height:auto">
<p style="font-size:16px;line-height:1.5;margin:10px 0 4px"><b>{escape(note["title"])}</b></p>
<p style="font-size:14px;line-height:1.65;margin:0 0 7px">{escape(note["caption"])}</p>
<p style="font-size:11px;line-height:1.55;color:#615e59;margin:0">{attribution}</p></td>'''


def feature(trend, article):
    originals = {p["url"]: p for p in article["images"]}
    originals.update({p["url"]: p for section in article["sections"] for p in section.get("looks", [])})
    cells = []
    seen = set()
    for note in trend["photoNotes"]:
        url = note["url"]
        if url in seen or url not in originals or not all(note.get(k, "").strip() for k in ("title", "caption")):
            raise ValueError("Each weekly photograph needs a matching public article image and caption")
        seen.add(url)
        cells.append(photo_card(note, originals[url]))
    photos = "".join("<tr>" + "".join(cells[i:i + 2]) + "</tr>" for i in range(0, len(cells), 2))
    return f'''<div style="padding:22px 16px 20px">
<p style="font-size:12px;color:#874533;margin:0 0 8px">流行趋势　/　{escape(trend["season"])}</p>
<h2 style="font-family:Georgia,'Songti SC',serif;font-size:28px;line-height:1.25;margin:0 0 16px">{escape(trend["title"])}</h2>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="width:100%;table-layout:fixed"><tbody>{photos}</tbody></table>
<p style="font-size:16px;line-height:1.8;margin:5px 0 12px">{escape(trend["description"])}</p>
<p style="font-size:14px;line-height:1.75;margin:0 0 12px"><b>试样笔记　</b>{escape(trend["application"])}</p>
{link("阅读全文", SITE + "/trends/" + article["slug"] + "/")}</div>'''


def publish_weekly(out, edition, headlines, articles):
    by_slug = {row["slug"]: row for row in articles}
    trends = edition.get("trends", [])
    if not trends or any(not t.get("photoNotes") or t["id"] not in by_slug for t in trends):
        return
    features = "".join(feature(t, by_slug[t["id"]]) for t in trends)
    news = []
    for item in headlines:
        label, separator, title = item["title"].partition("｜")
        kicker = f'<p style="font-size:12px;color:#874533;margin:0 0 6px">{escape(label)}</p>' if separator else ""
        news.append(f'''<div style="border-top:1px solid #c8c2b8;padding:18px 0">{kicker}
<h3 style="font-size:19px;line-height:1.4;margin:0 0 8px">{escape(title if separator else label)}</h3>
<p style="font-size:15px;line-height:1.75;margin:0 0 9px">{escape(item["summary"])}</p>
{link(item["source"]["title"], item["source"]["url"])}</div>''')
    week = escape(edition["week"])
    html = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="elan-week" content="{week}"><title>ÉLAN 周报 · {week}</title></head>
<body style="margin:0;background:#eeeae4;color:#201f1b;font-family:{FONT}">
<table role="presentation" width="100%" cellspacing="0" cellpadding="0"><tr><td align="center">
<table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="max-width:640px;background:#fffcf6;text-align:left"><tr><td>
<div style="background:#23231f;color:#fff9ee;padding:16px 20px">
<p style="font:36px Georgia,serif;margin:0">ÉLAN</p><p style="font-size:12px;margin:3px 0 0">时尚周报　/　{week}</p></div>
{features}<div style="padding:0 20px 10px">{''.join(news)}</div>
<!--elan-unsubscribe--></td></tr></table></td></tr></table></body></html>'''
    target = out / "weekly"
    target.mkdir(exist_ok=True)
    (target / "index.html").write_text(html, encoding="utf-8")
