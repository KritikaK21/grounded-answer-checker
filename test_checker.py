"""Run with python -m unittest."""

import subprocess
import sys
import unittest

from checker import EXAMPLES, check_answer, match_score, split_sentences, words


class CheckerTests(unittest.TestCase):
    def test_customer_support_scenarios(self):
        cases = [
            ("Fully supported", "Customers can return items within 30 days.",
             "Customers can return items within 30 days.", [True]),
            ("Numerical mismatch", "Refunds are processed within 7 days.",
             "Refunds are processed within 14 days.", [False]),
            ("Negation and partial support", "Shipping is free. Returns are not free.",
             "Shipping is free. Returns are free.", [True, False]),
            ("Policy interpretation", "Only premium members receive free shipping.",
             "All members receive free shipping.", [False]),
        ]
        for name, reference, answer, expected in cases:
            with self.subTest(name=name):
                self.assertEqual([r['supported'] for r in check_answer(reference, answer)], expected)

    def test_examples(self):
        expected = [[True], [False], [True, False]]
        for (name, reference, answer), labels in zip(EXAMPLES, expected):
            with self.subTest(name=name):
                self.assertEqual([r['supported'] for r in check_answer(reference, answer)], labels)

    def test_normalization(self):
        self.assertTrue(match_score('Paris IS in France!', 'Paris is in France.')[1])
        self.assertEqual(words('3.14'), ['3.14'])

    def test_overlap(self):
        score, supported = match_score('The museum opens at 9', 'Museum opens at 9')
        self.assertEqual(score, 1.0)
        self.assertTrue(supported)

    def test_numbers(self):
        self.assertFalse(match_score('Tickets cost 20 dollars', 'Tickets cost 12 dollars')[1])
        self.assertFalse(match_score('The rate is 3.5', 'The rate is 3.6')[1])

    def test_negation(self):
        self.assertFalse(match_score('The shop is open', 'The shop is not open')[1])
        self.assertFalse(match_score('The shop is not open', 'The shop is open')[1])
        self.assertTrue(match_score("The shop isn't open", 'The shop is not open')[1])

    def test_empty_and_splitting(self):
        self.assertEqual(check_answer('A fact.', '  '), [])
        self.assertFalse(check_answer('', 'A fact.')[0]['supported'])
        self.assertEqual(split_sentences('One. Two!\nThree?'), ['One.', 'Two!', 'Three?'])

    def test_best_evidence(self):
        result = check_answer('Berlin is in Germany. Paris is in France.', 'Paris is in France.')[0]
        self.assertTrue(result['supported'])
        self.assertEqual(result['evidence'], 'Paris is in France.')

    def test_cli(self):
        output = subprocess.check_output(
            [sys.executable, 'checker.py', '--reference', 'It costs 5 dollars.',
             '--answer', 'It costs 8 dollars.'], text=True)
        self.assertIn('Overall: Unsupported', output)
        examples = subprocess.check_output([sys.executable, 'checker.py'], text=True)
        self.assertIn('Overall: Partially supported', examples)

    def test_cli_requires_both_inputs(self):
        result = subprocess.run([sys.executable, 'checker.py', '--reference', 'A fact.'],
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)


if __name__ == '__main__':
    unittest.main()
