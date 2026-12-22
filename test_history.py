import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch, Mock

import config
import history
import main
from fetcher import SearchQuotaError, _check_fatal_http_error


class HistoryTests(TestCase):
    def test_limit(self):
        err = Mock(content=b'{"error":{"errors":[{"reason":"rateLimitExceeded"}]}}')
        err.resp.status = 429
        with self.assertRaises(SearchQuotaError):
            _check_fatal_http_error(err, "search")

    def test_repeated_id(self):
        with TemporaryDirectory() as folder, patch.object(config, "REPORTS_DIR", folder):
            old = dict(videoId="a", publishedAt=config.NOW.isoformat())
            Path(folder, "dark_1.json").write_text(json.dumps([old]))
            videos = [old, dict(videoId="b")]
            history.mark_new(videos)
            self.assertEqual([v["isNew"] for v in videos], [False, True])
            self.assertFalse(history.recover_empty_index())

    @patch.object(config, "YOUTUBE_API_KEY", "test")
    @patch.object(main, "get_youtube_client")
    @patch.object(main, "save_report")
    @patch.object(main, "recover_empty_index", return_value=False)
    def test_no_overwrite(self, recover, save, client):
        for outcome in ([], SearchQuotaError("quota")):
            with patch.object(main, "collect_dark_videos", side_effect=[outcome]):
                with self.assertRaises(SystemExit):
                    main.run()
        save.assert_not_called()
