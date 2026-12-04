"""检查 Git 发布清单，阻止过程文件、依赖和构建产物进入仓库。"""
from pathlib import Path
import json
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
EXACT = {'.gitignore', 'package.json', 'package-lock.json', 'playwright.config.ts', '.github/workflows/pages.yml'}
MANIFEST = json.loads((ROOT / 'website/publication.json').read_text())
PUBLIC_FILES = set(MANIFEST['book'] + MANIFEST['assets'])
PRIVATE = re.compile(r'审校|审查报告|复核报告|FINAL_REVIEW|(?:^|/)REVIEW\.md|\.backup|test-results|playwright-report|node_modules|__pycache__|\.DS_Store', re.I)

def allowed(path):
    if PRIVATE.search(path):
        return False
    if path in EXACT or path in PUBLIC_FILES:
        return True
    if path.startswith('website/'):
        return path in {
            'website/README.md', 'website/prepare.py', 'website/check_build.py', 'website/check_publication.py', 'website/publication.json',
            'website/pages/index.md', 'website/pages/contents.md', 'website/.vitepress/config.mts',
            'website/.vitepress/theme/index.ts', 'website/.vitepress/theme/style.css',
        } or bool(re.fullmatch(r'website/(?:tests/(?:test_[a-z_]+\.py|[a-z-]+\.spec\.ts)|\.vitepress/theme/components/[A-Za-z]+\.vue)', path))
    return False

def check():
    paths = subprocess.check_output(['git', 'ls-files', '-z', '--cached', '--others', '--exclude-standard'], cwd=ROOT).decode().split('\0')
    errors = [p for p in paths if p and not allowed(p)]
    errors += [p for p in paths if p and (ROOT / p).is_symlink()]
    if errors:
        print('以下文件不在公开发布清单中：\n' + '\n'.join(errors))
        return 1
    print(f'发布边界检查通过：{sum(bool(p) for p in paths)} 个公开文件。')
    return 0

if __name__ == '__main__':
    sys.exit(check())
