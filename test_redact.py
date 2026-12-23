import io
import tempfile
import unittest
from pathlib import Path
from redact import redact, redact_file

class RedactTests(unittest.TestCase):
    def test_mask_and_drop(self):
        dst = io.StringIO()
        count = redact(io.StringIO("id,email,note\n1,a@example.invalid,hello\n"), dst,
                       drop=["email"], mask=["note"])
        self.assertEqual(count, 1)
        self.assertEqual(dst.getvalue(), "id,note\n1,[REDACTED]\n")
        self.assertNotIn("example.invalid", dst.getvalue())

    def test_quoted_commas(self):
        dst = io.StringIO()
        redact(io.StringIO('name,tag\n"A,B",x\n'), dst, mask=["tag"])
        self.assertEqual(dst.getvalue(), 'name,tag\n"A,B",[REDACTED]\n')

    def test_invalid_columns(self):
        for opts in ({"drop": ["missing"]}, {"drop": ["id", "tag"]},
                     {"drop": ["tag"], "mask": ["tag"]}, {}):
            with self.subTest(opts=opts), self.assertRaises(ValueError):
                redact(io.StringIO("id,tag\n"), io.StringIO(), **opts)

    def test_malformed_header(self):
        with self.assertRaises(ValueError):
            redact(io.StringIO("id,id\n1,2\n"), io.StringIO(), mask=["id"])

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            src, dst = Path(directory) / "src", Path(directory) / "dst"
            src.write_text("a,b\n1,2\n")
            dst.write_text("remain")
            with self.assertRaises(FileExistsError):
                redact_file(src, dst, mask=["b"])
            self.assertEqual(dst.read_text(), "remain")

    def test_partial_output_removed(self):
        with tempfile.TemporaryDirectory() as directory:
            src, dst = Path(directory) / "src", Path(directory) / "dst"
            src.write_text("a,b\n1,2\n3\n")
            with self.assertRaises(ValueError):
                redact_file(src, dst, mask=["b"])
            self.assertFalse(dst.exists())

if __name__ == "__main__":
    unittest.main()
