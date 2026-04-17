import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.utils.platform import get_platform


class TestTempCleaner(unittest.TestCase):

    def _get_module(self):
        platform = get_platform()
        if platform == "windows":
            from src.modules.windows.temp_cleaner import TempCleanerModule
        else:
            from src.modules.linux.temp_cleaner import TempCleanerModule
        return TempCleanerModule()

    def test_scan_returns_list(self):
        module = self._get_module()
        results = module.scan()
        self.assertIsInstance(results, list)

    def test_scan_result_fields(self):
        module = self._get_module()
        for r in module.scan():
            self.assertIn(r.status, ("active", "disabled", "partial"))
            self.assertIsInstance(r.name, str)
            self.assertIsInstance(r.description, str)

    def test_dry_run_does_not_delete(self):
        """Dry run should not delete any files."""
        module = self._get_module()
        # Create a temp file to ensure there's something to scan
        with tempfile.NamedTemporaryFile(delete=False) as f:
            tmp_path = f.name
        try:
            results = module.fix(dry_run=True)
            self.assertTrue(os.path.exists(tmp_path), "Dry run should not delete files")
            self.assertIsInstance(results, list)
        finally:
            os.unlink(tmp_path)

    def test_fix_result_fields(self):
        module = self._get_module()
        results = module.fix(dry_run=True)
        for r in results:
            self.assertIsInstance(r.success, bool)
            self.assertIsInstance(r.message, str)


if __name__ == "__main__":
    unittest.main()
