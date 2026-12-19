import tempfile
import unittest
from pathlib import Path

from linecount.counter import (
    CountStats,
    count_file,
    count_text,
    iter_source_files,
    normalize_extensions,
)


class CountTextTest(unittest.TestCase):
    def test_python_mix(self):
        text = '# note\n\nprint(1)\n# second\n'
        stats = count_text(text, '.py')
        self.assertEqual(stats, CountStats(code=1, comment=2, blank=1))

    def test_shell_shebang_counts_as_comment(self):
        stats = count_text('#!/usr/bin/env bash\necho ok\n', '.sh')
        self.assertEqual(stats.comment, 1)
        self.assertEqual(stats.code, 1)

    def test_unknown_extension_counts_as_code(self):
        stats = count_text('# not a comment\nvalue\n', '.txt')
        self.assertEqual(stats.code, 2)
        self.assertEqual(stats.comment, 0)

    def test_total_includes_all_line_kinds(self):
        stats = CountStats(code=2, comment=3, blank=4)
        self.assertEqual(stats.total, 9)

    def test_normalize_extensions(self):
        self.assertEqual(normalize_extensions(['py', '.SH', '']), {'.py', '.sh'})


class CountFileTest(unittest.TestCase):
    def test_count_file_uses_suffix(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'sample.py'
            path.write_text('# note\nprint(1)\n', encoding='utf-8')
            stats = count_file(path)
            self.assertEqual(stats.comment, 1)
            self.assertEqual(stats.code, 1)

    def test_iter_source_files_filters_and_skips_hidden(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'a.py').write_text('x = 1\n', encoding='utf-8')
            (root / 'b.sh').write_text('echo ok\n', encoding='utf-8')
            (root / 'c.txt').write_text('plain\n', encoding='utf-8')
            hidden = root / '.cache'
            hidden.mkdir()
            (hidden / 'd.py').write_text('x = 2\n', encoding='utf-8')
            found = list(iter_source_files(root, {'.py'}))
            self.assertEqual([p.name for p in found], ['a.py'])

    def test_iter_source_files_accepts_single_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'single.py'
            path.write_text('x = 1\n', encoding='utf-8')
            found = list(iter_source_files(path, {'.py'}))
            self.assertEqual(found, [path])


if __name__ == '__main__':
    unittest.main()
