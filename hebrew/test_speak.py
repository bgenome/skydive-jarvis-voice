import unittest
from unittest.mock import patch
import speak as s

class Speech(unittest.TestCase):
    def test_real_model(self):
        t = 'בדקתי את ה־API ב־Kubernetes והשרת עובד.'
        r = s.point(t)
        self.assertRegex(r, s.MARK)
        self.assertEqual(s.MARK.sub('', r), t)

    def test_explicit(self):
        self.assertIn('סֵפֶר', s.point('קראתי סֵפֶר אתמול'))

    def test_mixed(self):
        r = s.plan("ה־API עובד עם GitHub Actions ו־CI/CD.")
        self.assertEqual([x for l,x in r if l=='en'], ['A P I','Git Hub Actions','C I C D.'])
        self.assertEqual([l for l,x in r],['he','en']*3)

    def test_technical(self):
        self.assertEqual(s.plan('C++ C# Node.js K8s M4 Pro'), [('en','C plus plus C sharp Node J S Kubernetes M four Pro')])

    def test_link(self):
        self.assertFalse(s.plan('https://example.com/key'))

    def test_fallback(self):
        with patch.object(s,'point',side_effect=ValueError):
            self.assertEqual(s.plan('שלום MCP'), [('he','שלום'),('en','M C P')])

    def test_voice(self):
        self.assertEqual(s.voices('Carmit he_IL # a\nDaniel en_GB # b\nCarmit (Enhanced) he_IL # c')['he'],'Carmit (Enhanced)')
        with self.assertRaises(SystemExit):
            s.voices('Daniel en_GB # b')

    def test_stdin(self):
        with patch('subprocess.Popen') as proc, patch('signal.signal'):
            proc.return_value.returncode=0
            s.speak([('he','שלום'),('en','-v test')],{'he':'Carmit','en':'Daniel'})
            self.assertEqual(proc.call_count,2)
            self.assertEqual(proc.call_args.args[0],['/usr/bin/say','-v','Daniel'])
            proc.return_value.communicate.assert_called_with(b'-v test')

    def test_stop(self):
        with patch('subprocess.Popen') as proc, patch('signal.signal') as signal:
            proc.return_value.poll.return_value=None
            proc.return_value.communicate.side_effect=lambda data: signal.call_args.args[1]()
            with self.assertRaises(SystemExit):
                s.speak([('he','שלום'),('en','text')],{'he':'Carmit','en':'Daniel'})
            proc.return_value.terminate.assert_called_once()
            self.assertEqual(proc.call_count,1)
