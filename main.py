"""
main.py — Viral Finder (Emagrecimento 50+ · Radar 14d Validados + Radar Precoce ≤3d · EN + ES)
"""
import logging
import sys
from fetcher import (
    YouTubeAPIError, SearchQuotaError,
    get_youtube_client,
    search_recent_videos,
    get_video_stats,
    get_channel_details,
)
from filter import filter_videos
from reporter import save_report
from history import mark_new, recover_empty_index
import config

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger(__name__)


def _run_search_pass(youtube, terms_by_lang: dict[str, list[str]], published_after: str, label: str) -> list[dict]:
    logger.info(f"\n📡 Passagem: {label} (desde {published_after})")
    collected = []
    for lang, region, lang_label in config.LANGUAGES:
        terms = terms_by_lang.get(lang, [])
        lang_count = 0
        for bucket in config.DURATION_BUCKETS:
            for term in terms:
                raw = search_recent_videos(
                    youtube,
                    term,
                    published_after,
                    video_duration=bucket,
                    lang=lang,
                    region=region,
                )
                for item in raw:
                    item["_searchTerm"] = term
                collected.extend(raw)
                lang_count += len(raw)
        logger.info(f"   🌍 {lang_label}: {lang_count} resultados brutos")
    return collected


def collect_dark_videos(youtube) -> list[dict]:
    logger.info("=" * 70)
    logger.info("💪 Viral Finder Emagrecimento 50+ — Radar Validados (≤14d) + Com Potencial (≤3d)")
    logger.info(
        f"📋 Validados (≤{config.VIDEO_MAX_AGE_DAYS}d): canal jovem ou tema de peso com sinal 50+ ou científico | "
        f"duração ≥ {config.VIDEO_MIN_DURATION_SECONDS // 60} min | "
        f"views ≥ {config.VIDEO_MIN_VIEWS:,} | ≥ {config.VIDEO_MIN_VIEWS_PER_DAY:,}/dia"
    )
    logger.info(
        f"🌱 Potencial (≤{config.POTENTIAL_MAX_AGE_DAYS}d): views ≥ {config.POTENTIAL_MIN_VIEWS:,} | "
        f"≥ {config.POTENTIAL_MIN_VIEWS_PER_DAY:,}/dia | outlier ≥ {config.POTENTIAL_MIN_OUTLIER}x"
    )
    logger.info("=" * 70)

    raw_14d = _run_search_pass(youtube, config.SEARCH_TERMS, config.SEARCH_PUBLISHED_AFTER, "Validados ≤ 14 dias")
    raw_3d  = _run_search_pass(youtube, config.POTENTIAL_SEARCH_TERMS, config.POTENTIAL_PUBLISHED_AFTER, "Radar Precoce ≤ 3 dias")

    # Deduplica priorizando resultados da busca dedicada de 3d (preserva termo mais específico)
    seen: dict[str, dict] = {}
    for v in raw_3d + raw_14d:
        if v["videoId"] not in seen:
            seen[v["videoId"]] = v
    unique = list(seen.values())
    logger.info(f"\n🔄 Vídeos únicos para inspeção: {len(unique)}")

    if not unique:
        return []

    video_ids = [v["videoId"] for v in unique]
    logger.info(f"📊 Buscando estatísticas de {len(video_ids)} vídeos...")
    video_stats = get_video_stats(youtube, video_ids)

    channel_ids = list({v["channelId"] for v in unique})
    logger.info(f"📢 Buscando detalhes de {len(channel_ids)} canais...")
    channel_details = get_channel_details(youtube, channel_ids)

    qualified = []
    for v in unique:
        result = filter_videos(
            [v],
            video_stats,
            channel_details,
            search_term=v.get("_searchTerm", ""),
            lang=v.get("language", "en"),
        )
        qualified.extend(result)

    n_pot = sum(1 for v in qualified if v.get("tier") == "potential")
    n_val = sum(1 for v in qualified if v.get("tier") == "validated")
    n_3d  = sum(1 for v in qualified if v.get("isRecent3d"))
    logger.info(f"\n✅ Total qualificados: {len(qualified)} (🌱 Potencial: {n_pot} | 🔥 Validados: {n_val} | ≤3d total: {n_3d})")
    return qualified


def run():
    if not config.YOUTUBE_API_KEY:
        logger.error("❌ YOUTUBE_API_KEY não definida!")
        sys.exit(1)

    total_terms = (
        sum(len(v) for v in config.SEARCH_TERMS.values())
        + sum(len(v) for v in config.POTENTIAL_SEARCH_TERMS.values())
    )
    logger.info("Consultas search.list previstas: %d", total_terms * len(config.DURATION_BUCKETS))

    try:
        youtube = get_youtube_client()
        videos = collect_dark_videos(youtube)
    except SearchQuotaError as err:
        if recover_empty_index():
            logger.warning("::warning::%s. Página vazia recuperada com dados históricos.", err)
            return
        logger.error("%s. Relatório preservado.", err)
        sys.exit(1)
    except YouTubeAPIError as err:
        logger.error(f"🛑 Execução abortada para proteger relatório atual: {err}")
        sys.exit(1)

    if not videos:
        logger.error("Nenhum vídeo qualificado. Relatório anterior preservado.")
        sys.exit(1)
    mark_new(videos)
    path = save_report(videos)
    logger.info(f"🎉 Relatório salvo em: {path}")


if __name__ == "__main__":
    run()
