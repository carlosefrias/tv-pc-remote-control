"""YouTube links shared from the phone ("Partilhar -> TV").

Turns whatever the YouTube app or a browser shares (youtu.be/ID, watch?v=ID,
shorts/ID, live/ID, m.youtube.com..., often inside a sentence) into the normal
desktop watch page, which the fullscreen helper then plays on the TV. Only
YouTube is accepted: the phone can't make the laptop open other sites.
Standard library only.
"""

import re
from urllib.parse import parse_qs, urlencode, urlsplit

HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com", "youtu.be", "www.youtu.be"}
VIDEO_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")
LIST_ID = re.compile(r"^[A-Za-z0-9_-]{2,64}$")
URL_IN_TEXT = re.compile(r"https?://\S+")


def watch_url(shared):
    """Shared text or link -> https://www.youtube.com/watch?v=... (keeps the
    playlist and start time). Raises ValueError if it isn't a YouTube video."""
    shared = str(shared or "").strip()
    m = URL_IN_TEXT.search(shared)
    if not m:
        raise ValueError("Não encontrei nenhum link no que foi partilhado")
    parts = urlsplit(m.group(0).rstrip(".,;)!?\"'"))
    host = (parts.hostname or "").lower()
    if parts.scheme not in ("http", "https") or host not in HOSTS:
        raise ValueError("Só links do YouTube podem ser enviados para a TV")
    query = parse_qs(parts.query)
    path = [p for p in parts.path.split("/") if p]

    vid = None
    if host.endswith("youtu.be"):
        vid = path[0] if path else None
    elif path[:1] == ["watch"]:
        vid = (query.get("v") or [None])[0]
    elif len(path) >= 2 and path[0] in ("shorts", "live", "embed", "v"):
        vid = path[1]
    if not vid or not VIDEO_ID.match(vid):
        raise ValueError("Este link do YouTube não é de um vídeo")

    params = {"v": vid}
    lst = (query.get("list") or [None])[0]
    if lst and LIST_ID.match(lst):
        params["list"] = lst
    start = (query.get("t") or query.get("start") or [None])[0]
    if start and re.match(r"^\d+s?$", start):
        params["t"] = start.rstrip("s") + "s"
    return "https://www.youtube.com/watch?" + urlencode(params)
