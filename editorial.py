"""Triagem editorial EN/ES. Apenas o título determina a elegibilidade."""
import re
import unicodedata

import config


def normalize(text):
    plain = unicodedata.normalize("NFKD", text.casefold())
    plain = "".join(c for c in plain if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9+]+", " ", plain).strip()


def pattern(words):
    return re.compile(r"\b(?:" + words + r")\b")


OFF_TOPIC = pattern(
    r"reto (?:de )?[0-9]+ dias|[0-9]+ day challenge|follow along|workout motivation|"
    r"hypertrophy|hipertrofia|bodybuilding|culturismo|bulking|gym music|workout music|"
    r"(?:build|gain|grow)(?:ing)? (?:more |lean )?muscle|muscle (?:growth|gain|building)|"
    r"(?:ganar|aumentar|desarrollar) (?:masa muscular|musculos?)|ganancia muscular"
)
AGE = re.compile(
    r"\b(?:after|over|past|aged|despues de|a partir de|mayores de|mas de) (?:los )?[5-9]\d\b"
    r"(?! (?:pounds|lbs|kilos|kg|days|dias|minutes|minutos|steps|pasos)\b)|"
    r"\b[5-9]\d(?:\+|s\b| (?:years? old|anos)\b)|\b(?:older adults?|seniors?|adultos mayores)\b"
)
RESEARCH = pattern(
    r"studies|study|research|trials?|science|evidence|meta analysis|systematic review|"
    r"estudios?|investigacion|ensayos?|ciencia|evidencia|metaanalisis|revision sistematica"
)
ABDOMEN = pattern(
    r"(?:belly|abdominal|stomach|visceral) fat|waistline|grasa (?:abdominal|visceral)|"
    r"barriga|reducir cintura"
)
WEIGHT = pattern(
    r"weight (?:loss|gain|management|regain|maintenance)|(?:lose|losing|gain|gaining) weight|"
    r"fat (?:loss|burning)|(?:lose|losing|burn|burning|reduce) (?:body )?fat|obesity|"
    r"adelgaz\w*|obesidad|(?:bajar|perder|perdida|aumento|control|subir) (?:de )?peso|"
    r"(?:perder|pierdes|quemar|quema|reducir|perdida) (?:de )?grasa"
)
METABOLIC = pattern(
    r"insulin resistance|resistencia a la insulina|prediabetes|blood sugar|glucosa|"
    r"glucemia|fatty liver|higado graso|metabolism|metabolismo|type 2 diabetes|diabetes tipo 2"
)
MEDICATION = pattern(r"glp ?1|ozempic|mounjaro|wegovy|semaglutide?|tirzepatide?")
APPETITE = pattern(
    r"satiety|saciedad|appetite|apetito|hunger|hambre|intermittent fasting|ayuno intermitente|"
    r"binge eating|atracones|food cravings|antojos|meal timing|horarios de comida"
)
TOPICS = [
    (config.MEDICATION, MEDICATION),
    (config.HORMONES, pattern(r"cortisol")),
    (config.MENOPAUSE, pattern(r"(?:peri|post|pos)?menopaus\w*")),
    (config.MUSCLE, pattern(r"muscle|musculo|masa muscular|lean mass|masa magra")),
    (config.METABOLIC, METABOLIC),
    (config.MOVEMENT, pattern(r"tai chi|walk\w*|steps|exercise|caminar|caminata\w*|pasos|ejercicio\w*")),
    (config.SLEEP, pattern(r"sleep|sueno|dormir")),
    (config.NUTRITION, pattern(r"protein\w*|fiber|fibra|satiety|saciedad|hunger|hambre|appetite|apetito|fasting|ayuno|diet\w*|meals?|comidas?")),
    (config.BELLY, ABDOMEN),
]


def evaluate(title, description=""):
    title = normalize(title)
    if OFF_TOPIC.search(title):
        return None
    context = title + " " + normalize(description[:350])
    age = bool(AGE.search(context))
    study = bool(RESEARCH.search(context))
    direct = bool(WEIGHT.search(title) or ABDOMEN.search(title))
    if direct:
        niche = next((name for name, regex in TOPICS if regex.search(title)), config.WEIGHT)
    elif MEDICATION.search(title):
        niche = config.MEDICATION
    elif METABOLIC.search(title):
        niche = config.METABOLIC
    elif "cortisol" in title and (APPETITE.search(title) or pattern("sleep|sueno|dormir").search(title)):
        niche = config.HORMONES
    elif APPETITE.search(title):
        niche = config.NUTRITION
    else:
        return None
    return {"niche": niche, "weightFocus": direct, "ageSignal": age, "studySignal": study}


CATEGORIES = ("Alta compatibilidade", "Oportunidades", "Temas complementares")


def category(video):
    if not video["weightFocus"]:
        return CATEGORIES[2]
    return CATEGORIES[0] if video["ageSignal"] and video["studySignal"] else CATEGORIES[1]


def priority(video):
    return (-CATEGORIES.index(category(video)), video.get("isNew", True),
            video["ageSignal"], video["studySignal"], video["viewsPerDay"])
