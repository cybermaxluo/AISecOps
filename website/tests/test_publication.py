"""发布清单应允许维护源码，同时拒绝报告、备份和生成目录。"""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('publication', Path(__file__).parents[1] / 'check_publication.py')
publication = importlib.util.module_from_spec(spec)
spec.loader.exec_module(publication)

class PublicationTest(unittest.TestCase):
    def test_private_and_generated_files_are_rejected(self):
        for path in ['FINAL_REVIEW.md', 'AISecOps_外部审校报告.md', 'website/REVIEW.md', 'website/.generated/index.md', 'website/.vitepress/dist/index.html', 'website/.vitepress/book.json', '.backup/screenshot.png', 'node_modules/package.json', 'chapters/迁移临时记录/README.md', 'chapters/第01部分_基础与战略治理/第01章_企业架构基础/1.99_站点上线计划.md', 'assets/images/pages-review/手机截图.png']:
            with self.subTest(path=path):
                self.assertFalse(publication.allowed(path))

    def test_book_and_necessary_source_are_allowed(self):
        for path in ['README.md', 'docs/AUTHORS.md', 'chapters/第01部分_基础与战略治理/第01章_企业架构基础/1.0_执行摘要.md', 'assets/images/chapter_01/01_Enterprise_Architecture_Three_Layers_v6.png', 'website/.vitepress/theme/components/BookHome.vue', 'website/tests/reading.spec.ts', '.github/workflows/pages.yml']:
            with self.subTest(path=path):
                self.assertTrue(publication.allowed(path))
