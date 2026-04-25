import os
import sys
import unittest
from unittest.mock import patch, MagicMock

# Ensure parent dir is importable
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import assistant

class AssistantTests(unittest.TestCase):
    def setUp(self):
        os.environ['ASSISTANT_TEST_MODE'] = '1'

    def tearDown(self):
        os.environ.pop('ASSISTANT_TEST_MODE', None)

    def test_ask_ai_test_mode(self):
        resp = assistant.ask_ai('Hello world')
        self.assertIn('simulated AI response', resp)

    def test_compile_python(self):
        out = assistant.compile_code("print('hello')", 'python')
        self.assertIn('hello', out)

    @patch('assistant.subprocess.Popen')
    def test_run_kali_tool(self, mock_popen):
        mock_popen.return_value = MagicMock()
        res = assistant.run_kali_tool('nmap')
        self.assertEqual(res, 'Launched nmap')

    @patch('assistant.ask_ai')
    def test_process_command_ai(self, mock_ask):
        mock_ask.return_value = 'AI-REPLY'
        res = assistant.process_command('what is python')
        self.assertEqual(res, 'AI-REPLY')

if __name__ == '__main__':
    unittest.main()
