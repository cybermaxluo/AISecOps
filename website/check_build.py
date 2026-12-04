"""检查最终 HTML 的站内链接、图片和锚点；只对实际构建产物作判断。"""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'website/.vitepress/dist'
BASE = '/AISecOps/'

class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.ids, self.links, self.headings = set(), [], 0
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.add(attrs['id'])
        if tag == 'h1':
            self.headings += 1
        if tag in ('a', 'link') and attrs.get('href'):
            self.links.append(attrs['href'])
        if tag in ('img', 'script') and attrs.get('src'):
            self.links.append(attrs['src'])

def check():
    metadata = json.loads((ROOT / 'website/.vitepress/book.json').read_text())
    expected = {p['route'].lstrip('/') for p in metadata['pages']} | {'index.html', 'contents.html', '404.html'}
    actual = {str(p.relative_to(DIST)) for p in DIST.rglob('*.html')}
    errors = [f'页面集合不符：缺少 {expected - actual}，多出 {actual - expected}'] if expected != actual else []
    pages = {name: Page(DIST / name) for name in actual}
    checked = 0
    for name, page in pages.items():
        if name != '404.html' and page.headings != 1:
            errors.append(f'{name}: 期望一个主标题，实际 {page.headings}')
        for link in page.links:
            url = urlsplit(urljoin('https://local.test' + BASE + name, link))
            if url.netloc != 'local.test' or url.scheme not in ('http', 'https'):
                continue
            checked += 1
            if not url.path.startswith(BASE):
                errors.append(f'{name}: 链接未包含部署路径 {link}')
                continue
            target = unquote(url.path[len(BASE):])
            if not target or target.endswith('/'):
                target += 'index.html'
            file = DIST / target
            if not file.is_file():
                errors.append(f'{name}: 文件不存在 {link}')
            elif url.fragment and target in pages and unquote(url.fragment) not in pages[target].ids:
                errors.append(f'{name}: 锚点不存在 {link}')
    if errors:
        print('\n'.join(sorted(set(errors))))
        return 1
    print(f'通过：{len(pages)} 个 HTML 页面，{checked} 个站内链接与资源引用，锚点均可达。')
    return 0

if __name__ == '__main__':
    sys.exit(check())
