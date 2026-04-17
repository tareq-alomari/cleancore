import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.utils.platform import get_platform


class TestDiskAnalyzer(unittest.TestCase):

    def _get_module(self):
        platform = get_platform()
        if platform == "windows":
            from src.modules.windows.disk_analyzer import DiskAnalyzerModule
            return DiskAnalyzerModule()
        self.skipTest("DiskAnalyzer Windows-only")

    def test_scan_returns_list(self):
        module = self._get_module()
        results = module.scan()
        self.assertIsInstance(results, list)

    def test_get_top_folders(self):
        module = self._get_module()
        folders = module.get_top_folders("C:\\", top=5)
        self.assertIsInstance(folders, list)
        self.assertLessEqual(len(folders), 5)
        if len(folders) > 1:
            self.assertGreaterEqual(folders[0]["size"], folders[1]["size"])


if __name__ == "__main__":
    unittest.main()
