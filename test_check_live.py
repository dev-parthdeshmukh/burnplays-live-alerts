import unittest

import check_live

PAGE = '<link rel="canonical" href="https://www.youtube.com/channel/UC123">{}'
BADGE = '"text":"{}","badgeStyle":"THUMBNAIL_OVERLAY_BADGE_STYLE_{}","animationActivationTargetId":"{}"'


class ParseLiveTest(unittest.TestCase):
    def test_offline_channel(self):
        past = BADGE.format("2:45:48", "DEFAULT", "abcdefghijk")
        self.assertEqual(check_live.parse_live(PAGE.format(past), "UC123"), [])

    def test_running_stream_is_listed_once(self):
        live = BADGE.format("LIVE", "LIVE", "abcdefghijk")
        self.assertEqual(check_live.parse_live(PAGE.format(live * 2), "UC123"), ["abcdefghijk"])

    def test_scheduled_stream_is_ignored(self):
        upcoming = BADGE.format("Upcoming", "DEFAULT", "abcdefghijk")
        self.assertEqual(check_live.parse_live(PAGE.format(upcoming), "UC123"), [])

    def test_unexpected_page_fails_loudly(self):
        with self.assertRaises(RuntimeError):
            check_live.parse_live("<html>blocked</html>", "UC123")

    def test_message_pings_only_the_role(self):
        message = check_live.build_message("abcdefghijk", "Title", "123")
        self.assertIn("https://www.youtube.com/watch?v=abcdefghijk", message["content"])
        self.assertEqual(message["allowed_mentions"], {"parse": [], "roles": ["123"]})


if __name__ == "__main__":
    unittest.main()
