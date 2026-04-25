import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import assistant

class AdvancedTests(unittest.TestCase):
    def setUp(self):
        os.environ['ASSISTANT_TEST_MODE'] = '1'
        # ensure clean files
        for f in ['flashcards.json','schedules.json','user_profile.json']:
            p = os.path.join(os.path.dirname(assistant.__file__), f)
            try:
                if os.path.exists(p): os.remove(p)
            except Exception:
                pass

    def tearDown(self):
        os.environ.pop('ASSISTANT_TEST_MODE', None)

    def test_flashcards_add_and_list(self):
        ok = assistant.add_flashcard('What is 2+2?', '4')
        self.assertTrue(ok)
        cards = assistant.list_flashcards()
        self.assertEqual(len(cards), 1)
        self.assertEqual(cards[0]['q'], 'What is 2+2?')

    def test_schedule_test_mode(self):
        res = assistant.schedule_command('in 10 seconds', 'say hello')
        self.assertTrue('scheduled (test)' in res)
        jobs = assistant.list_schedules()
        self.assertTrue(isinstance(jobs, list))

    def test_profile_set_get(self):
        ok = assistant.set_profile('name', 'Tester')
        self.assertTrue(ok)
        p = assistant.get_profile()
        self.assertEqual(p.get('name'), 'Tester')

if __name__ == '__main__':
    unittest.main()
