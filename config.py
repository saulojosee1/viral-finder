import os
from datetime import datetime, timedelta, timezone

# ── API ───────────────────────────────────────────────────────────────────────
YOUTUBE_API_KEY = os.environ.get("YOUTUBE_API_KEY", "")

# ── Critérios: Canal jovem + Vídeos Validados (4–14d) + Com Potencial (≤ 3d) ──
CHANNEL_MAX_AGE_DAYS       = 180     # canais criados há no máximo 6 meses
VIDEO_MIN_DURATION_SECONDS = 480     # 8 minutos ou mais (médios + longos)

# Categoria 1 — 🔥 Já Validados (até 14 dias)
VIDEO_MAX_AGE_DAYS         = 14
VIDEO_MIN_VIEWS            = 15_000
VIDEO_MIN_VIEWS_PER_DAY    = 800

# Categoria 2 — 🌱 Com Potencial (até 3 dias · Faixa Equilibrada)
POTENTIAL_MAX_AGE_DAYS     = 3
POTENTIAL_MIN_VIEWS        = 3_000
POTENTIAL_MIN_VIEWS_PER_DAY = 1_000
POTENTIAL_MIN_OUTLIER      = 1.5     # views ÷ inscritos >= 1.5x

# ── Exclusões (GTA 6 + formatos com rosto/podcast/react/gameplay) ─────────────
EXCLUDED_TERMS = [
    # Jogos / GTA 6
    "gta 6", "gta6", "gta vi", "grand theft auto 6", "grand theft auto vi",
    # Formatos não-dark / com rosto / cortes / gameplay
    "podcast", "cortes", "podcast clip", "vlog", "daily vlog",
    "react", "reaction", "reagindo", "reaccionando",
    "gameplay", "walkthrough", "playthrough", "let's play", "lets play",
    "livestream", "live stream", "ao vivo", "en vivo",
    "entrevista", "interview", "#shorts",
]

# ── Idiomas de busca (apenas fora do PT para remodelar pro PT-BR) ─────────────
LANGUAGES = [
    ("en", "US", "English 🇺🇸"),
    ("es", "ES", "Español 🇪🇸"),
]

# Faixas buscadas na YouTube API para cobrir tudo >= 8 min (4-20 min + >20 min)
DURATION_BUCKETS = ["medium", "long"]

MAX_RESULTS_PER_TERM = 50

# ── Datas ─────────────────────────────────────────────────────────────────────
NOW = datetime.now(timezone.utc)
CHANNEL_MIN_CREATED       = NOW - timedelta(days=CHANNEL_MAX_AGE_DAYS)
VIDEO_MIN_PUBLISHED       = NOW - timedelta(days=VIDEO_MAX_AGE_DAYS)
POTENTIAL_MIN_PUBLISHED   = NOW - timedelta(days=POTENTIAL_MAX_AGE_DAYS)
SEARCH_PUBLISHED_AFTER    = VIDEO_MIN_PUBLISHED.strftime("%Y-%m-%dT%H:%M:%SZ")
POTENTIAL_PUBLISHED_AFTER = POTENTIAL_MIN_PUBLISHED.strftime("%Y-%m-%dT%H:%M:%SZ")

# ── Saída ─────────────────────────────────────────────────────────────────────
REPORTS_DIR = "reports"

# 7 buscas por idioma em 14 dias, 5 no radar de 3 dias.
SEARCH_TERMS = {
    "en": [
        "weight loss after 50 science explained",
        "visceral fat after 60 research",
        "menopause weight gain studies",
        "fiber satiety weight loss older adults",
        "walking for weight loss over 50",
        "insulin resistance belly fat after 50",
        "preserve muscle during weight loss over 60",
    ],
    "es": [
        "bajar de peso después de los 50 ciencia",
        "grasa visceral después de los 60 estudios",
        "aumento de peso menopausia evidencia",
        "fibra saciedad adelgazar adultos mayores",
        "caminar para adelgazar después de los 50",
        "resistencia a la insulina grasa abdominal mayores de 50",
        "perder grasa sin perder músculo después de los 60",
    ],
}

POTENTIAL_SEARCH_TERMS = {
    "en": [
        "weight loss over 50 new study",
        "belly fat after 60",
        "menopause belly fat",
        "protein appetite fat loss after 50",
        "sleep weight loss older adults",
    ],
    "es": [
        "adelgazar después de los 50 nuevo estudio",
        "grasa abdominal después de los 60",
        "barriga menopausia",
        "proteína saciedad perder grasa mayores de 50",
        "sueño pérdida de peso adultos mayores",
    ],
}

# Ordem de preferência quando o título aborda mais de um subnicho.
MENOPAUSE = "Peso na menopausa"
METABOLIC = "Saúde metabólica"
MOVEMENT = "Caminhada e movimento"
MUSCLE = "Preservação muscular ao emagrecer"
NUTRITION = "Alimentação e saciedade"
SLEEP = "Sono e apetite"
BELLY = "Gordura abdominal e visceral"
WEIGHT = "Emagrecimento e manutenção"

DARK_CHANNEL_FORMAT = {
    MENOPAUSE: "Diferencie mudanças de peso e de cintura e explique quem participou do estudo.",
    METABOLIC: "Mostre a relação entre glicemia e peso e diferencie associação de causa.",
    MOVEMENT: "Traduza os minutos de caminhada do estudo em uma rotina semanal possível.",
    MUSCLE: "Explique com uma balança a diferença entre perder gordura e perder músculo.",
    NUTRITION: "Compare duas refeições comuns e explique o que se mediu sobre fome e saciedade.",
    SLEEP: "Compare duração do sono, apetite e peso sem prometer perda de peso.",
    BELLY: "Ilustre a diferença entre gordura visceral e subcutânea e como o estudo mediu a mudança.",
    WEIGHT: "Mostre o resultado médio, a duração do estudo e um hábito aplicável no dia a dia.",
}
