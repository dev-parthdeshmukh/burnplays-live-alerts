import unittest

import check_live

PAGE = '<link rel="canonical" href="https://www.youtube.com/{}">{}'
VIDEO = "watch?v=abcdefghijk"


class ParseLiveTest(unittest.TestCase):
    def test_offline_channel(self):
        self.assertIsNone(check_live.parse_live(PAGE.format("channel/UC123", "")))

    def test_running_stream(self):
        body = '"videoViewCountRenderer":{"viewCount":{"runs":[{"text":"12"},{"text":" watching now"}]}'
        self.assertEqual(check_live.parse_live(PAGE.format(VIDEO, body)), "abcdefghijk")

    def test_running_stream_without_view_count(self):
        body = '"videoDetails":{"videoId":"abcdefghijk","title":"x","isLive":true'
        self.assertEqual(check_live.parse_live(PAGE.format(VIDEO, body)), "abcdefghijk")

    def test_scheduled_stream_is_ignored(self):
        body = '"videoDetails":{"videoId":"abcdefghijk","isLive":true,"isUpcoming":true' + " " * 500
        body += '"videoViewCountRenderer":{"viewCount":{"runs":[{"text":"3"},{"text":" waiting"}]}'
        self.assertIsNone(check_live.parse_live(PAGE.format(VIDEO, body)))

    def test_unexpected_page_fails_loudly(self):
        with self.assertRaises(RuntimeError):
            check_live.parse_live("<html>blocked</html>")

    def test_message_pings_only_the_role(self):
        message = check_live.build_message("abcdefghijk", "Title", "123")
        self.assertIn("https://www.youtube.com/watch?v=abcdefghijk", message["content"])
        self.assertEqual(message["allowed_mentions"], {"parse": [], "roles": ["123"]})


if __name__ == "__main__":
    unittest.main()
