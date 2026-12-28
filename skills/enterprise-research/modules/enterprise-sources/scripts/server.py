"""Read-only Chinese financial news MCP server."""
import asyncio
from datetime import datetime, timedelta, timezone
import json
import re
from typing import Annotated
from urllib.parse import urljoin, urlsplit
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup
from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

server = FastMCP("国内财经新闻")
READ_ONLY = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True)
CST = timezone(timedelta(hours=8))
NEWSNOW = "https://newsnow.busiyi.world/api/s?id="
FEEDS = {
    "cls-telegraph": ("cls-telegraph", "快讯"),
    "cls-depth": ("cls-depth", "文章"),
    "wallstreetcn-quick": ("wallstreetcn-quick", "快讯"),
    "wallstreetcn-news": ("wallstreetcn-news", "文章"),
    "jin10": ("jin10", "快讯"),
    "gelonghui": ("gelonghui", "快讯"),
    "xueqiu-hotstock": ("xueqiu-hotstock", "热榜"),
}
PAGES = {
    "eastmoney": ("eastmoney", "https://finance.eastmoney.com/", r"/a/20\d{16,}\.html$"),
    "sina": ("sina", "https://finance.sina.com.cn/", r"/20\d{2}-\d{2}-\d{2}/doc-[\w-]+\.shtml$"),
    "ths": ("ths", "https://news.10jqka.com.cn/", r"/(?:20\d{6}/)?c\d+\.shtml$"),
    "yicai": ("yicai", "https://www.yicai.com/news/", r"^/news/\d+\.html$"),
    "caixin": ("caixin", "https://www.caixin.com/", r"/20\d{2}-\d{2}-\d{2}/\d+\.html$"),
    "stcn": ("stcn", "https://www.stcn.com/", r"^/article/detail/\d+\.html$"),
    "cs": ("cs", "https://www.cs.com.cn/", r"/(?:detail_|t)20\d{6,}(?:_\d+)?\.html$"),
    "cnstock": ("cnstock", "https://www.cnstock.com/", r"(?:/(?:commonDetail|detail)/\d+|/t20\d{6}_\d+)(?:\.html)?$"),
    "zqrb": ("zqrb", "http://www.zqrb.cn/", r"/20\d{2}-\d{2}-\d{2}/A\d+\.html$"),
    "xinhuanet": ("xinhuanet", "https://www.news.cn/fortune/index.htm", r"^/fortune/20\d{6}/\w+/c\.html$"),
    "jrj": ("jrj", "https://www.jrj.com.cn/", r"/20\d{2}/\d{2}/\d+\.shtml$"),
    "nbd": ("nbd", "https://www.nbd.com.cn/", r"^/articles/20\d{2}-\d{2}-\d{2}/\d+\.html$"),
    "21jingji": ("21jingji", "https://www.21jingji.com/", r"^/article/20\d{6}/\w+/\w+\.html$"),
    "jiemian": ("jiemian", "https://www.jiemian.com/lists/4.html", r"^/article/\d+\.html$"),
    "cnfin": ("cnfin", "https://www.cnfin.com/", r"^/kx/detail/20\d{6}/\d+_\d+\.html$"),
    "jjckb": ("jjckb", "https://www.jjckb.cn/", r"/20\d{6}/\w+/c\.html$"),
    "ce": ("ce", "https://www.ce.cn/", r"/t20\d{6}_\d+\.shtml$"),
    "people": ("people", "https://finance.people.com.cn/", r"/20\d{2}/\d{4}/c\d+-\d+\.html$"),
    "chinanews": ("chinanews", "https://www.chinanews.com.cn/finance/", r"^/cj/20\d{2}/\d{2}-\d{2}/\d+\.shtml$"),
    "ifeng": ("ifeng", "https://finance.ifeng.com/", r"^/c/[A-Za-z0-9]+$"),
    "netease": ("netease", "https://money.163.com/", r"^/money/article/[A-Z0-9]+\.html$"),
}
DEFAULTS = [
    "cls-telegraph", "wallstreetcn-quick", "jin10", "gelonghui",
    "eastmoney", "sina", "yicai", "caixin", "stcn", "cnfin",
]
DATE = re.compile(r"(?:^|/|_|/t)(20\d{2})[-/]?(\d{2})[-/]?(\d{2})(?=[/_-]|[0-9])")


def read_url(url: str, timeout: int = 8) -> bytes:
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    for attempt in range(3):
        try:
            with urlopen(request, timeout=timeout) as response:
                data = response.read(3_000_001)
            break
        except HTTPError as error:
            if attempt == 2 or error.code not in {500, 502, 503, 504}:
                raise
        except (URLError, TimeoutError, ConnectionError):
            if attempt == 2:
                raise
    if len(data) > 3_000_000:
        raise ValueError("上游返回超过 3 MB")
    return data


def feed_time(value: int | str | None) -> str | None:
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(value / 1000, CST).isoformat(timespec="seconds")
    if isinstance(value, str):
        stamp = datetime.fromisoformat(value)
        if stamp.tzinfo:
            return stamp.astimezone(CST).isoformat(timespec="seconds")
    return None


def page_items(url: str, pattern: str) -> list[dict]:
    raw = read_url(url)
    utf8 = raw.decode("utf-8", errors="replace")
    text = utf8 if utf8.count("\ufffd") < 4 else raw.decode("gb18030", errors="replace")
    tree = BeautifulSoup(text, "html.parser")
    domain = re.sub(r"^(?:www|finance|news|money)\.", "", urlsplit(url).hostname)
    rows = {}
    for anchor in tree.find_all("a", href=True):
        link = urlsplit(urljoin(url, anchor["href"]))
        if link.scheme not in {"http", "https"} or not link.hostname:
            continue
        if not (link.hostname == domain or link.hostname.endswith("." + domain)):
            continue
        if not re.search(pattern, link.path):
            continue
        heading = anchor.find(["h1", "h2", "h3", "h4", "h5"])
        title = " ".join((anchor.get("title") or (heading or anchor).get_text(" ", strip=True)).split())
        if len(title) < 6 or len(title) > 220 or not re.search(r"[\u4e00-\u9fff]", title):
            continue
        day = DATE.search(link.path)
        item = {"title": title, "url": link._replace(query="", fragment="").geturl()}
        if day:
            try:
                item["date_in_url"] = datetime(*map(int, day.groups())).date().isoformat()
            except ValueError:
                pass  # 链接中的编号未必是日期，仍保留标题和链接。
        rows.setdefault(item["url"], item)
    return sorted(rows.values(), key=lambda item: item.get("date_in_url", ""), reverse=True)


@server.tool(annotations=READ_ONLY)
def list_sources() -> dict:
    """列出支持的国内财经信源、内容类型和来源 ID。"""
    return {
        **{key: {"name": name, "type": kind, "via": "NewsNow"} for key, (name, kind) in FEEDS.items()},
        **{key: {"name": name, "type": "公开页面新闻链接", "via": url} for key, (name, url, _) in PAGES.items()},
    }


def fetch_source(key: str, limit: int, query: str) -> dict:
    source = list_sources()[key]
    reply = {"source": key, **source}
    if key in FEEDS:
        raw = json.loads(read_url(NEWSNOW + key))
        rows = [
            {
                "title": item["title"],
                "url": item["url"],
                "published_at": feed_time(item.get("pubDate") or (item.get("extra") or {}).get("date")),
            }
            for item in raw["items"]
            if item.get("title") and item.get("url", "").startswith(("https://", "http://"))
        ]
        reply["feed_updated_at"] = feed_time(raw.get("updatedTime"))
    else:
        _, url, pattern = PAGES[key]
        rows = page_items(url, pattern)
    if not rows:
        raise ValueError("上游未返回可识别的新闻条目")
    reply["items"] = [item for item in rows if query in item["title"].casefold()][:limit]
    return reply


@server.tool(annotations=READ_ONLY)
async def get_news(
    sources: Annotated[list[str] | None, Field(max_length=30)] = None,
    limit: Annotated[int, Field(ge=1, le=25)] = 5,
    keyword: Annotated[str, Field(max_length=100)] = "",
) -> dict:
    """取指定信源的当前快讯、热榜或公开新闻标题和原文链接。sources 为空时查十个常用源。limit 为每个信源的条数。keyword 仅筛选当次取回的标题。"""
    keys = list(dict.fromkeys(sources or DEFAULTS))
    unknown = [key for key in keys if key not in list_sources()]
    if unknown:
        raise ValueError("未知信源：" + "、".join(unknown) + "。请先调用 list_sources。")

    slots = asyncio.Semaphore(6)
    query = keyword.strip().casefold()

    async def fetch(key: str) -> dict:
        try:
            async with slots:
                return await asyncio.to_thread(fetch_source, key, limit, query)
        except Exception as error:
            return {"source": key, "error": f"{type(error).__name__}: {error}"}

    return {
        "fetched_at": datetime.now(CST).isoformat(timespec="seconds"),
        "results": await asyncio.gather(*(fetch(key) for key in keys)),
    }


if __name__ == "__main__":
    server.run()
