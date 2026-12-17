"""
Live TV streaming module for the Discord music bot.

Activation:
    TV_ENABLED=true          in .env
    TV_STREAM_URL=<url>      in .env  (optional if always passed via /tv start <url>)

Supported stream types:
    hls_tvkaista  – tvkaista.org HLS streams (full browser-fingerprint headers injected)
    hls_generic   – any other .m3u8 URL (reconnect flags only)
    rtmp          – RTMP streams (no reconnect flags; FFmpeg handles natively)
    youtube       – YouTube live URLs resolved via yt-dlp before playback
    http          – generic HTTP audio/video streams (reconnect flags)

URL refresh:
    YouTube stream URLs expire. The original URL is always stored in
    client.tv_stream_url so it can be re-extracted on reconnect.
    For tvkaista, use /tv update <url> to swap in a fresh URL with a new token.
"""
import asyncio
import shlex
from typing import Optional

# Exact headers from the working curl command. Each line ends with \r\n; the block also
# ends with \r\n so FFmpeg does not warn "No trailing CRLF found in HTTP header."
_TVKAISTA_HEADERS = (
    "User-Agent: Mozilla/5.0 (X11; Linux x86_64; rv:140.0) Gecko/20100101 Firefox/140.0\r\n"
    "Accept: */*\r\n"
    "Accept-Language: en-US,en;q=0.5\r\n"
    "Origin: https://www.tvkaista.org\r\n"
    "Connection: keep-alive\r\n"
    "Referer: https://www.tvkaista.org/\r\n"
    "Sec-Fetch-Dest: empty\r\n"
    "Sec-Fetch-Mode: cors\r\n"
    "Sec-Fetch-Site: cross-site\r\n"
)

TV_DEFAULT_MAX_RESTARTS = 3
TV_DEFAULT_RESTART_WINDOW_SECONDS = 60

_YT_HOSTS = frozenset({
    "youtube.com", "www.youtube.com", "youtu.be",
    "m.youtube.com", "music.youtube.com",
})


def check_dependencies() -> list:
    missing = []
    try:
        import yt_dlp  # noqa: F401
    except ImportError:
        missing.append("yt-dlp")
    return missing


def detect_stream_type(url: str) -> str:
    """
    Classify a stream URL into one of five types used for FFmpeg option selection.

    Returns one of: 'hls_tvkaista', 'rtmp', 'youtube', 'hls_generic', 'http'
    """
    lower = url.lower()
    if "tvkaista" in lower:
        return "hls_tvkaista"
    if lower.startswith("rtmp://"):
        return "rtmp"
    try:
        from urllib.parse import urlparse
        host = urlparse(url).netloc.lower()
        if host in _YT_HOSTS:
            return "youtube"
    except Exception:
        pass
    if ".m3u8" in lower:
        return "hls_generic"
    return "http"


async def resolve_stream_url(url: str) -> str:
    """
    Return the playable URL for a given input.

    Non-YouTube URLs are returned as-is.
    YouTube URLs are resolved via yt-dlp (run in a thread to avoid blocking the event loop).

    Raises RuntimeError if yt-dlp extraction fails, so the caller can surface the error
    to the Discord channel.
    """
    if detect_stream_type(url) != "youtube":
        return url

    def _extract():
        import yt_dlp
        opts = {
            "format": "bestaudio/best",
            "quiet": True,
            "no_warnings": True,
            "noplaylist": True,
        }
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=False)
            resolved = info.get("url") or info.get("manifest_url")
            if not resolved:
                raise RuntimeError("yt-dlp returned no stream URL for this YouTube link.")
            return resolved

    try:
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, _extract)
    except RuntimeError:
        raise
    except Exception as exc:
        raise RuntimeError(f"yt-dlp failed to resolve YouTube URL: {exc}") from exc


def build_ffmpeg_before_options(resolved_url: str) -> str:
    """
    Return the before_options string for discord.FFmpegPCMAudio.

    Takes the resolved (post-yt-dlp) URL — not the original YouTube URL.
    RTMP gets no reconnect flags; tvkaista gets full browser headers; all others
    get reconnect flags only.
    """
    stream_type = detect_stream_type(resolved_url)

    if stream_type == "rtmp":
        return ""

    reconnect = "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5"

    if stream_type == "hls_tvkaista":
        return f"{reconnect} -headers {shlex.quote(_TVKAISTA_HEADERS)}"

    return reconnect


_LOOPBACK_BINDS = frozenset({"127.0.0.1", "::1", "localhost"})
_LOOPBACK_HOSTNAMES = frozenset({"127.0.0.1", "::1", "localhost"})
WEBHOOK_MAX_BODY_BYTES = 8 * 1024


def _host_header_is_loopback(host_header: str) -> bool:
    """Return True if an HTTP Host header names a loopback address."""
    host = (host_header or "").strip().lower()
    if not host:
        return False
    if host.startswith("["):
        # Bracketed IPv6 literal, optionally followed by :port
        end = host.find("]")
        if end == -1:
            return False
        host = host[1:end]
    elif host.count(":") == 1:
        host = host.split(":", 1)[0]
    return host in _LOOPBACK_HOSTNAMES


async def start_webhook_server(on_url_received, secret: str, port: int, bind: str = "127.0.0.1"):
    """Start a tiny HTTP endpoint the Chrome extension can POST fresh URLs to.

    Authentication: send ``Authorization: Bearer <TV_WEBHOOK_SECRET>``.
    For backward compatibility a ``"secret"`` field in the JSON body is still
    accepted when the header is absent; this fallback will be removed later.

    Expects JSON body: {"url": "<stream url>"}

    The server binds to loopback (127.0.0.1) by default. Set ``bind`` (from
    TV_WEBHOOK_BIND) to another address only if you need remote access and
    have put the endpoint behind TLS or a firewall. While bound to loopback,
    requests whose Host header is not a loopback name are rejected to block
    DNS-rebinding attacks from web pages.

    Returns the aiohttp AppRunner so the caller can shut it down if needed.
    """
    import hmac

    from aiohttp import web

    if not secret:
        raise ValueError("start_webhook_server requires a non-empty secret")
    bind = (bind or "127.0.0.1").strip()
    loopback_only = bind.lower() in _LOOPBACK_BINDS
    expected = secret.encode("utf-8")

    def _secret_matches(candidate) -> bool:
        if not isinstance(candidate, str) or not candidate:
            return False
        return hmac.compare_digest(candidate.encode("utf-8"), expected)

    @web.middleware
    async def host_guard(request, handler):
        if loopback_only and not _host_header_is_loopback(request.headers.get("Host", "")):
            return web.Response(status=403, text="forbidden host")
        return await handler(request)

    async def handle_update(request):
        auth = request.headers.get("Authorization", "")
        header_secret = None
        if auth[:7].lower() == "bearer ":
            header_secret = auth[7:].strip()
        try:
            body = await request.json()
        except web.HTTPRequestEntityTooLarge:
            return web.Response(status=413, text="body too large")
        except Exception:
            return web.Response(status=400, text="bad json")
        if not isinstance(body, dict):
            return web.Response(status=400, text="bad json")
        candidate = header_secret if header_secret is not None else body.get("secret")
        if not _secret_matches(candidate):
            return web.Response(status=401, text="unauthorized")
        url = str(body.get("url", ""))
        if not url.startswith("https://") and not url.startswith("rtmp://"):
            return web.Response(status=400, text="url must be https or rtmp")
        await on_url_received(url)
        return web.Response(text="ok")

    async def handle_status(request):
        return web.Response(text="tv-webhook ok")

    app = web.Application(middlewares=[host_guard], client_max_size=WEBHOOK_MAX_BODY_BYTES)
    app.router.add_post("/tv/update", handle_update)
    app.router.add_get("/tv/status", handle_status)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, bind, port)
    try:
        await site.start()
    except Exception:
        await runner.cleanup()
        raise
    return runner
