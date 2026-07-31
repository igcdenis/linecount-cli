import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from linecount.cli import parse_extensions, run


class ParseExtensionsTest(unittest.TestCase):
    def test_accepts_leading_dots_and_case(self):
        self.assertEqual(parse_extensions('py, .SH'), {'.py', '.sh'})

    def test_rejects_empty_value(self):
        with self.assertRaises(ValueError):
            parse_extensions(' , ')


class RunTest(unittest.TestCase):
    def test_json_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'demo.py'
            path.write_text('# note\nprint(1)\n', encoding='utf-8')
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = run([tmp, '--ext', 'py', '--json'])
            payload = json.loads(out.getvalue())
            self.assertEqual(code, 0)
            self.assertEqual(payload['total']['comment'], 1)
            self.assertEqual(payload['total']['code'], 1)

    def test_no_matches_returns_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, 'demo.py').write_text('x = 1\n', encoding='utf-8')
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                code = run([tmp, '--ext', 'rs'])
            self.assertEqual(code, 1)
            self.assertIn('no files matched', err.getvalue())

    def test_missing_path_returns_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / 'absent'
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                code = run([str(missing), '--ext', 'py'])
            self.assertEqual(code, 2)
            self.assertIn('path not found', err.getvalue())

    def test_table_output_has_total(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, 'demo.sh').write_text('#!/bin/sh\necho ok\n', encoding='utf-8')
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = run([tmp, '--ext', 'sh'])
            self.assertEqual(code, 0)
            self.assertIn('total', out.getvalue())


if __name__ == '__main__':
    unittest.main()
