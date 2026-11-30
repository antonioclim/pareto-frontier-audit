"""Regression checks for the distribution verifier, without third-party dependencies."""
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from verify import check


class DistributionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.file = self.root / 'sample.txt'
        self.file.write_bytes(b'example\n')
        self.line = hashlib.sha256(self.file.read_bytes()).hexdigest() + '  sample.txt\n'
        self.manifest = self.root / 'SHA256SUMS.txt'
        self.manifest.write_text(self.line, encoding='utf-8')

    def test_valid(self):
        self.assertEqual(check(self.root)[0], 1)

    def test_changed(self):
        self.file.write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'Checksum mismatch'):
            check(self.root)

    def test_missing(self):
        self.file.unlink()
        with self.assertRaisesRegex(ValueError, 'Missing'):
            check(self.root)

    def test_extra(self):
        (self.root / 'foreign.txt').touch()
        with self.assertRaisesRegex(ValueError, 'Unexpected files'):
            check(self.root)

    def test_duplicate(self):
        self.manifest.write_text(self.line * 2)
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            check(self.root)

    def test_path_traversal(self):
        self.manifest.write_text(self.line.replace('sample.txt', '../sample.txt'))
        with self.assertRaisesRegex(ValueError, 'Invalid'):
            check(self.root)

    def test_malformed(self):
        self.manifest.write_text('invalid\n')
        with self.assertRaisesRegex(ValueError, 'Malformed'):
            check(self.root)

    def test_empty(self):
        self.manifest.write_text('')
        with self.assertRaisesRegex(ValueError, 'Empty'):
            check(self.root)

    def test_symlink(self):
        self.file.unlink()
        other = self.root / 'actual.txt'
        other.write_bytes(b'example\n')
        try:
            self.file.symlink_to(other)
        except OSError:
            self.skipTest('Symbolic links unavailable')
        with self.assertRaisesRegex(ValueError, 'symbolic-link'):
            check(self.root)


if __name__ == '__main__':
    unittest.main()
