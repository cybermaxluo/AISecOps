"""GitHub 详细目录和网页目录必须指向同一份完整书稿。"""
from pathlib import Path
import importlib.util
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('book', ROOT / 'website/prepare.py')
book = importlib.util.module_from_spec(spec)
spec.loader.exec_module(book)

class ContentsTest(unittest.TestCase):
    def test_all_sections_are_present_with_current_titles(self):
        entries, _ = book.discover(ROOT)
        toc = ROOT / 'docs/AISecOps_TOC.md'
        links = {(toc.parent / path).resolve(): title for title, path in re.findall(r'^#### \[([^\]]+)\]\(([^)]+)\)', toc.read_text(), re.M)}
        sections = [entry for entry in entries if entry['kind'] == 'section']
        self.assertEqual({entry['source'] for entry in sections}, set(links))
        for entry in sections:
            with self.subTest(source=entry['source'].name):
                self.assertEqual(' '.join(entry['title'].split()), ' '.join(links[entry['source']].split()))
