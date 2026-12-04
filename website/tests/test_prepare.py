"""确保书稿生成与发布边界稳定，不依赖整个真实书稿运行测试。"""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

MODULE = Path(__file__).parents[1] / 'prepare.py'

class BookPreparationTest(unittest.TestCase):
    def setUp(self):
        self.assertTrue(MODULE.is_file(), '书稿生成器尚未实现')
        spec = importlib.util.spec_from_file_location('book_prepare', MODULE)
        self.book = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.book)
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.chapter = self.root / 'chapters/第01部分_基础/第01章_架构'
        self.chapter.mkdir(parents=True)
        for name in ['README.md', '1.0_摘要.md', '1.2_业务.md', '1.10_案例.md']:
            (self.chapter / name).write_text('# ' + name.removesuffix('.md'))
        (self.root / 'website').mkdir()
        (self.root / 'website/publication.json').write_text(json.dumps({'book': [str(p.relative_to(self.root)) for p in self.chapter.glob('*.md')], 'assets': []}))

    def test_discovery_orders_numbers_and_excludes_reports(self):
        (self.chapter / 'FINAL_REVIEW.md').write_text('# 私有报告')
        (self.root / 'AISecOps_外部审校报告.md').write_text('# 私有报告')
        (self.chapter / 'notes.md').write_text('# 私有记录')
        (self.chapter / '1.99_站点上线计划.md').write_text('# 私有计划')
        entries, parts = self.book.discover(self.root)
        sections = [e for e in entries if e['kind'] == 'section']
        self.assertEqual([e['source'].name for e in sections], ['1.0_摘要.md', '1.2_业务.md', '1.10_案例.md'])
        self.assertEqual(parts[0]['chapters'][0]['number'], 1)
        self.assertFalse(any('REVIEW' in str(e['source']) or 'notes' in str(e['source']) for e in entries))

    def test_directory_and_encoded_image_links_are_portable(self):
        image = self.root / 'assets/images/chapter_01/测试 图.png'
        image.parent.mkdir(parents=True)
        image.write_bytes(b'example image')
        manifest = self.root / 'website/publication.json'
        data = json.loads(manifest.read_text())
        data['assets'].append(str(image.relative_to(self.root)))
        manifest.write_text(json.dumps(data))
        source = self.chapter / '1.0_摘要.md'
        routes = {self.chapter / 'README.md': '/read/ch01/index.html'}
        output = self.root / 'generated'
        result = self.book.transform('[目录](./)\n\n![图](../../../assets/images/chapter_01/%E6%B5%8B%E8%AF%95%20%E5%9B%BE.png)\n', source, routes, self.root, output)
        self.assertIn('[目录](/read/ch01/index.html)', result)
        self.assertIn('/images/chapter_01/%E6%B5%8B%E8%AF%95%20%E5%9B%BE.png', result)
        self.assertNotIn('/AISecOps/images', result)
        self.assertEqual((output / 'public/images/chapter_01/测试 图.png').read_bytes(), b'example image')

    def test_code_examples_are_not_rewritten(self):
        source = self.chapter / '1.0_摘要.md'
        text = '```markdown\n[example](./README.md)\n{{ value }}\n```\n'
        result = self.book.transform(text, source, {}, self.root, self.root / 'generated')
        self.assertEqual(result, text)

    def test_private_link_is_rejected_instead_of_copied_or_published(self):
        private = self.root / 'AISecOps_外部审校报告.md'
        private.write_text('private')
        with self.assertRaisesRegex(ValueError, '未列入公开内容'):
            self.book.transform('[报告](../../../AISecOps_外部审校报告.md)', self.chapter / 'README.md', {}, self.root, self.root / 'generated')

    def test_image_symlink_cannot_escape_book(self):
        with tempfile.TemporaryDirectory() as outside:
            secret = Path(outside) / 'secret.png'
            secret.write_bytes(b'private')
            image = self.root / 'assets/images/hidden.png'
            image.parent.mkdir(parents=True)
            image.symlink_to(secret)
            with self.assertRaisesRegex(ValueError, '图片不在公开图片目录'):
                self.book.transform('![图](../../../assets/images/hidden.png)', self.chapter / 'README.md', {}, self.root, self.root / 'generated')

    def test_duplicate_chapter_heading_is_adapted_without_changing_source(self):
        source = self.chapter / 'README.md'
        source.write_text('# 第1章\n\n# 第1章 架构基础\n\n正文\n')
        result = self.book.transform(source.read_text(), source, {}, self.root, self.root / 'generated')
        self.assertTrue(result.startswith('# 第1章 架构基础\n'))
        self.assertEqual(source.read_text().count('# 第1章'), 2)

if __name__ == '__main__':
    unittest.main()
