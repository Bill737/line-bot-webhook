import unittest
from unittest.mock import patch

import main
from voice_text import MAX_VOICE_TEXT_CHARS, normalize_voice_text, prepare_voice_text


class SearchAndVoiceTests(unittest.TestCase):
    def test_web_search_requires_explicit_lookup_or_what_is_this(self):
        self.assertTrue(main.should_use_web_search("請搜尋胡桃官方角色故事"))
        self.assertTrue(main.should_use_web_search("這個網站是什麼"))
        self.assertTrue(main.should_use_web_search("what is this"))
        self.assertFalse(main.should_use_web_search("胡桃今天陪我聊天"))
        self.assertFalse(main.should_use_web_search("推薦一首歌給我"))
        self.assertFalse(main.should_use_web_search("什麼是生死邊界"))

    def test_voice_text_removes_sources_and_has_a_safe_limit(self):
        text = "這是回答。\n\n參考來源：\n- https://example.com\n" + ("很長的內容，" * 800)
        normalized = normalize_voice_text(text)
        self.assertNotIn("https://", normalized)
        self.assertNotIn("參考來源", normalized)
        self.assertLessEqual(len(normalized), MAX_VOICE_TEXT_CHARS + 1)
        self.assertIn("clear Mandarin", prepare_voice_text("你好"))

    def test_fish_audio_retries_transient_failure_and_accepts_mp3(self):
        transient = type("Response", (), {"ok": False, "status_code": 503, "content": b"", "headers": {}})()
        success = type("Response", (), {"ok": True, "status_code": 200, "content": b"ID3audio", "headers": {}})()
        with patch.object(main.requests, "post", side_effect=[transient, success]) as post, patch.object(main.time, "sleep") as sleep:
            result = main.request_fish_audio({"text": "你好"})
        self.assertEqual(result, b"ID3audio")
        self.assertEqual(post.call_count, 2)
        sleep.assert_called_once_with(0.8)

    def test_fish_direction_is_playful_but_serious_when_needed(self):
        playful = main.add_fish_emotion_direction("來玩個猜謎吧！")
        serious = main.add_fish_emotion_direction("我最近很害怕。")
        self.assertIn("mischievous", playful)
        self.assertIn("no joking", serious)
        self.assertEqual(playful.count("["), 1)
        self.assertNotIn("[short pause]", playful)


if __name__ == "__main__":
    unittest.main()
