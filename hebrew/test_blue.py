import unittest
from unittest.mock import Mock
from neural import phonemes, MARK


class Voice(unittest.TestCase):
    def setUp(self):
        self.p = Mock()
        self.p.renikud.phonemize.return_value='shalom'
        self.p._espeak.return_value='eɪpiːaɪ'

    def test_prefix(self):
        self.assertEqual(phonemes(self.p,'בדקתי את ה־API'), 'shalom ha eɪpiːaɪ')
        self.p._espeak.assert_called_once_with('API','en')
        self.assertFalse(MARK.search(self.p.renikud.phonemize.call_args.args[0]))

    def test_english(self):
        phonemes(self.p,'GitHub Actions')
        self.p.renikud.phonemize.assert_not_called()
        self.p._espeak.assert_called_once_with('Git Hub Actions','en')

    def test_no_links(self):
        self.assertEqual(phonemes(self.p,'https://example.org'),'')

    def test_english_failure(self):
        self.p._espeak.return_value='API'
        with self.assertRaises(RuntimeError):
            phonemes(self.p,'API')
