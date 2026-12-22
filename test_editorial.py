import unittest

import config
import editorial
import reporter
from filter import filter_videos


class EditorialTest(unittest.TestCase):
    def test_noise(self):
        for title in ("Hipertrofia y pérdida de grasa", "Build muscle and lose fat",
                      "Triceps exercises ranked by science", "Joint pain over 60",
                      "Reto 15 días para adelgazar", "Blood sugar after meals"):
            with self.subTest(title=title):
                self.assertIsNone(editorial.evaluate(title, "weight loss study"))

    def test_topics(self):
        for title, niche in [
            ("Perder grasa sin perder músculo después de los 60", config.MUSCLE),
            ("Menopause weight gain explained", config.MENOPAUSE),
            ("Walking for weight loss", config.MOVEMENT),
            ("Proteína y saciedad para adelgazar", config.NUTRITION),
            ("Sleep and belly fat", config.SLEEP),
            ("Glucosa en adultos mayores", config.METABOLIC),
            ("Visceral fat over 50", config.BELLY),
            ("Weight loss maintenance", config.WEIGHT),
        ]:
            with self.subTest(title=title):
                self.assertEqual(editorial.evaluate(title)["niche"], niche)

    def test_age_and_science(self):
        self.assertFalse(editorial.evaluate("Lose weight over 50 days")["ageSignal"])
        profile = editorial.evaluate("Perder peso", "Nuevo estudio en mayores de 50")
        self.assertTrue(profile["ageSignal"] and profile["studySignal"])

    def test_pipeline(self):
        now = config.NOW.isoformat()
        titles = ["Gym music", "Weight loss", "Estudio sobre barriga después de los 60",
                  "Blood sugar for seniors", "Weight loss after 50"]
        raw = [{"videoId": t, "channelId": "c"} for t in titles]
        stats = {t: dict(title=t, duration="PT9M", viewCount=30000-i*1000,
                         tags=["weight loss"], publishedAt=now, thumbnailUrl="", likeCount=1)
                 for i, t in enumerate(titles)}
        channels = {"c": dict(channelTitle="Channel", subscriberCount=1000, createdAt=now)}
        videos = filter_videos(raw, stats, channels, "weight loss study over 50", "es")
        ranked = sorted(videos, key=editorial.priority, reverse=True)
        self.assertEqual([v["videoTitle"] for v in ranked], [titles[i] for i in (2, 4, 1, 3)])
        html = reporter.generate_html(videos, "test")
        self.assertIn("Menção científica", html)
        self.assertNotIn("Gym music", html)
        reporter.generate_html([], "test")
