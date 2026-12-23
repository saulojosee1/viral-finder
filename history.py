"""Histórico de vídeos efetivamente publicados, indexado pelo ID do YouTube."""
import json
from pathlib import Path

import config
import editorial
from filter import is_video_recent, is_channel_new


def recent_history():
    history = {}
    files = sorted(Path(config.REPORTS_DIR).glob("dark_*.json"))
    for path in files:
        for video in json.loads(path.read_text(encoding="utf-8")):
            if is_video_recent(video["publishedAt"]):
                history[video["videoId"]] = video
    return history


def mark_new(videos):
    history = recent_history()
    for video in videos:
        video["isNew"] = video["videoId"] not in history


def recover_empty_index():
    """Recupera somente uma página vazia. Nunca substitui uma coleta válida."""
    from reporter import generate_html

    root = Path(config.REPORTS_DIR)
    paths = sorted(root.glob("dark_*.json"))
    if not paths or json.loads(paths[-1].read_text(encoding="utf-8")):
        return False
    index = root / "index.html"
    if index.exists() and "youtube.com/watch?v=" in index.read_text(encoding="utf-8"):
        return False
    videos = []
    for video in recent_history().values():
        if video.get("durationSecs", 0) < config.VIDEO_MIN_DURATION_SECONDS:
            continue
        if not is_channel_new({"createdAt": video.get("channelCreated")}):
            continue
        profile = editorial.evaluate(video["videoTitle"])
        if profile:
            videos.append(dict(video, **profile, isNew=False))
    if not videos:
        return False
    html = generate_html(videos, "Histórico recuperado · cota do YouTube esgotada. "
                         "Sem nova coleta. Métricas das consultas anteriores.")
    index.write_text(html, encoding="utf-8")
    return True
