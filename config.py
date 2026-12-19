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

# ── Termos de busca — Passagem 14 dias (7 × 2 × 2 × 100 = 2.800 units) ────────
SEARCH_TERMS = {
    "en": [
        "burn belly fat science",
        "lose weight fast method",
        "ozempic mounjaro weight loss",
        "muscle hypertrophy science",
        "tendon strength joint pain",
        "reduce cortisol inflammation",
        "fat loss explained animation",
    ],
    "es": [
        "quemar grasa abdominal barriga",
        "como bajar de peso metodo",
        "ozempic mounjaro bajar peso",
        "hipertrofia ganar masa muscular",
        "fortalecer tendones articulaciones",
        "bajar cortisol inflamacion",
        "ayuno intermitente perder grasa",
    ],
}

# ── Termos de busca — Passagem dedicada ≤ 3 dias (5 × 2 × 2 × 100 = 2.000 units)
# Total diário estimado: 2.800 + 2.000 = 4.800 units (limite gratuito: 10.000/dia)
POTENTIAL_SEARCH_TERMS = {
    "en": [
        "burn belly fat",
        "weight loss ozempic",
        "muscle hypertrophy",
        "tendon joint pain",
        "cortisol fat loss",
    ],
    "es": [
        "quemar grasa abdominal",
        "bajar de peso ozempic",
        "hipertrofia muscular",
        "tendones articulaciones",
        "perder grasa metodo",
    ],
}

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

# ── Subnichos de Saúde & Performance (classificação + compatibilidade/formato) ─
DARK_SUBNICHES = [
    ("Emagrecimento & Gordura Abdominal", [
        "emagrec", "perder peso", "gordura", "barriga", "abdomen", "abdômen",
        "belly fat", "lose weight", "weight loss", "fat loss", "burn fat", "visceral",
        "bajar de peso", "adelgazar", "grasa abdominal", "quema grasa", "quemar grasa",
        "metabolismo", "metabolism", "jejum", "intermittent fasting", "ayuno", "caloric",
    ]),
    ("Remédios, GLP-1 & Suplementos", [
        "remedio", "remédio", "medicamento", "ozempic", "mounjaro", "wegovy",
        "semaglutid", "tirzepatid", "glp-1", "glp1", "suplement", "supplement",
        "creatina", "creatine", "berberina", "berberine", "pastilla", "farmaco",
        "fármaco", "pill", "orlistat", "sibutramina", "whey", "magnesio", "magnésio",
    ]),
    ("Hipertrofia & Massa Muscular", [
        "hipertrofia", "hypertrophy", "muscle growth", "build muscle", "ganhar massa",
        "massa muscular", "ganar masa", "musculo", "músculo", "muscular",
        "treino", "workout", "testosteron", "protein", "proteina", "proteína",
        "strength", "força", "fuerza", "biceps", "bíceps", "squat", "agachamento",
    ]),
    ("Tendões, Articulações & Dor", [
        "tendao", "tendão", "tendoes", "tendões", "tendon", "tendons", "tendinit",
        "ligament", "joint", "joints", "articulac", "articulaç", "joelho", "knee",
        "ombro", "shoulder", "lombar", "back pain", "coluna", "spine", "fascia",
        "mobility", "mobilidade", "movilidad", "colageno", "colágeno", "collagen",
        "lesao", "lesão", "injury", "rehab", "cartilag", "menisco", "isometr",
    ]),
    ("Saúde, Hormônios & Longevidade", [
        "saude", "saúde", "health", "salud", "longevidade", "longevity", "longevidad",
        "inflamacao", "inflamação", "inflammation", "inflamacion", "cortisol",
        "insulina", "insulin", "sono", "sleep", "intestino", "gut health",
        "hormonio", "hormônio", "hormone", "diabetes", "figado", "fígado", "liver",
        "coracao", "coração", "heart", "glucose", "glicose", "autophagy", "autofagia",
    ]),
]

DARK_CHANNEL_COMPAT = {
    "Emagrecimento & Gordura Abdominal": 97,
    "Remédios, GLP-1 & Suplementos":     96,
    "Hipertrofia & Massa Muscular":      94,
    "Tendões, Articulações & Dor":       95,
    "Saúde, Hormônios & Longevidade":    98,
    "Ciência & Tecnologia":              88,
    "Educação":                          88,
    "Entretenimento":                    75,
}

DARK_CHANNEL_FORMAT = {
    "Emagrecimento & Gordura Abdominal": "Animação 3D do corpo + mecanismo da queima de gordura + narração científica",
    "Remédios, GLP-1 & Suplementos":     "Comparativos visuais + gráficos de estudo + alertas/mecanismo de ação narrado",
    "Hipertrofia & Massa Muscular":      "Anatomia muscular animada + biomecânica + estudos de hipertrofia narrados",
    "Tendões, Articulações & Dor":       "Anatomia de tendões/ligamentos + demonstração de carga/recuperação + narração",
    "Saúde, Hormônios & Longevidade":    "Mini-documentário médico/biológico + diagramas animados + rotina prática",
}
