"""由唯一书稿源生成阅读站；只处理明确列入的公开内容。"""
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit
import json
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
GITHUB = 'https://github.com/cybermaxluo/AISecOps/blob/main/'
PUBLIC_DOCS = {
    'docs/README.md': 'preface',
    'docs/AUTHORS.md': 'authors',
    'docs/GLOSSARY.md': 'glossary',
    'docs/CONTRIBUTING.md': 'contributing',
    'docs/附录B_安全框架与标准映射.md': 'frameworks',
    'README.md': 'about-book',
}

def title_of(path):
    headings = re.findall(r'^# (.+)', path.read_text(), re.M)
    if not headings:
        raise ValueError(f'书稿缺少标题：{path}')
    return headings[0].strip()

def discover(root):
    """按明确的书稿清单和正式层级生成目录，不自动收录临时 Markdown。"""
    root = root.resolve()
    public = set(json.loads((root / 'website/publication.json').read_text())['book'])
    for filename in public:
        source = root / filename
        if not source.is_file() or source.is_symlink() or not source.resolve().is_relative_to(root):
            raise ValueError(f'公开书稿缺失、为链接或在仓库外：{filename}')
    entries, parts = [], []
    for part in sorted((root / 'chapters').glob('第*部分_*')):
        match = re.fullmatch(r'第(\d+)部分_(.+)', part.name)
        if not match or not part.is_dir():
            continue
        if not any(path.startswith(str(part.relative_to(root)) + '/') for path in public):
            continue
        part_number = int(match[1])
        part_title = match[2].replace('AI驱动', 'AI 驱动').replace('身份网络', '身份、网络')
        part_data = {'number': part_number, 'title': part_title, 'link': f'/parts/{part_number:02d}.html', 'chapters': []}
        if str((part / 'README.md').relative_to(root)) in public:
            entries.append({'source': part / 'README.md', 'route': f'parts/{part_number:02d}', 'kind': 'part', 'part': part_title, 'chapter': '', 'title': part_title})
        for chapter in sorted(part.glob('第*章_*')):
            chapter_match = re.fullmatch(r'第(\d+)章_(.+)', chapter.name)
            if not chapter_match or not chapter.is_dir():
                continue
            if not any(path.startswith(str(chapter.relative_to(root)) + '/') for path in public):
                continue
            number = int(chapter_match[1])
            title = chapter_match[2].replace('AI驱动', 'AI 驱动')
            chapter_data = {'number': number, 'title': title, 'link': f'/read/ch{number:02d}/index.html', 'sections': []}
            candidates = [(None, chapter / 'README.md')]
            for source in chapter.glob('*.md'):
                section = re.fullmatch(rf'{number}\.(\d+)_.+\.md', source.name)
                if section and not re.search(r'审校|审查|REVIEW|review', source.name):
                    candidates.append((int(section[1]), source))
            for section_number, source in sorted(candidates, key=lambda item: -1 if item[0] is None else item[0]):
                if str(source.relative_to(root)) not in public:
                    continue
                if not source.is_file() or source.is_symlink():
                    raise ValueError(f'正式章节文件缺失或为链接：{source}')
                slug = 'index' if section_number is None else f'{number}-{section_number}'
                route = f'read/ch{number:02d}/{slug}'
                entry = {'source': source, 'route': route, 'kind': 'chapter' if section_number is None else 'section',
                         'part': part_title, 'partNumber': part_number, 'chapterNumber': number,
                         'chapter': f'第 {number} 章 · {title}', 'title': title_of(source)}
                entries.append(entry)
                chapter_data['sections'].append({'text': '本章导读' if section_number is None else entry['title'], 'link': '/' + route + '.html'})
            part_data['chapters'].append(chapter_data)
        parts.append(part_data)
    for filename, route in PUBLIC_DOCS.items():
        source = root / filename
        if filename in public:
            entries.append({'source': source, 'route': route, 'kind': 'reference', 'part': '阅读与查阅', 'chapter': '', 'title': title_of(source)})
    return entries, parts

def transform(text, source, routes, root, destination):
    """只适配链接和重复首页标题；保留代码示例和原始书稿。"""
    root = root.resolve()
    images_root = (root / 'assets/images').resolve()
    routes = {path.resolve(): route for path, route in routes.items()}
    public_assets = set(json.loads((root / 'website/publication.json').read_text())['assets'])

    def rewrite_url(raw, image=False):
        raw = raw.strip()
        title = ''
        if raw.startswith('<') and '>' in raw:
            closing = raw.index('>')
            url, title = raw[1:closing], raw[closing+1:]
        else:
            pieces = re.split(r'\s+(?=["\'])', raw, maxsplit=1)
            url = pieces[0]
            if len(pieces) > 1:
                title = ' ' + pieces[1]
        parsed = urlsplit(url)
        if url.startswith('#'):
            return raw
        if url.startswith(GITHUB):
            target = root / unquote(url[len(GITHUB):].split('#')[0])
        elif parsed.scheme or url.startswith('//'):
            return raw
        else:
            target = source.parent / unquote(parsed.path)
        target = target.resolve()
        if target.is_dir():
            target = target / 'README.md'
        fragment = '#' + parsed.fragment if parsed.fragment else ''
        if image:
            if not target.is_relative_to(images_root) or not target.is_file():
                raise ValueError(f'图片不在公开图片目录：{source}: {url}')
            if str(target.relative_to(root)) not in public_assets:
                raise ValueError(f'图片未列入公开内容：{source}: {url}')
            relative = target.relative_to(images_root)
            output = destination / 'public/images' / relative
            output.parent.mkdir(parents=True, exist_ok=True)
            if not output.exists():
                shutil.copy2(target, output)
            return '/images/' + quote(str(relative), safe='/') + fragment + title
        if target in routes:
            # README 的旧 emoji 标题移除后，作者寄语的锚点已变化。
            if fragment == '#-作者寄语':
                fragment = '#作者寄语'
            return routes[target] + fragment + title
        raise ValueError(f'链接目标未列入公开内容：{source}: {url}')

    def prose(line):
        line = re.sub(r'(!?)\[([^\]]*)\]\(([^\n]*?)\)', lambda m: f'{m[1]}[{m[2]}]({rewrite_url(m[3], bool(m[1]))})', line)
        return line.replace('{{', '&#123;&#123;').replace('}}', '&#125;&#125;')

    lines = text.splitlines()
    if len(lines) > 2 and lines[0].startswith('# ') and lines[1] == '' and lines[2].startswith('# '):
        lines = lines[2:]
    output, fence = [], None
    for line in lines:
        marker = re.match(r'^\s*(`{3,}|~{3,})', line)
        if marker:
            fence = None if fence == marker[1][0] else marker[1][0]
            output.append(line)
        elif fence:
            output.append(line)
        else:
            # 行内代码也必须保持原样。
            chunks = re.split(r'(`+[^`]*`+)', line)
            output.append(''.join(chunk if chunk.startswith('`') else prose(chunk) for chunk in chunks))
    return '\n'.join(output) + '\n'

def prepare(root=ROOT, destination=None):
    root = root.resolve()
    destination = destination or root / 'website/.generated'
    marker = destination / '.aisecops-generated'
    if destination.exists():
        if not marker.is_file():
            raise ValueError(f'拒绝清理未标记为生成目录的路径：{destination}')
        shutil.rmtree(destination)
    destination.mkdir(parents=True)
    marker.write_text('AISecOps generated reading site. Do not edit.\n')
    entries, parts = discover(root)
    routes = {e['source']: '/' + e['route'] + '.html' for e in entries}
    routes[root / 'docs/AISecOps_TOC.md'] = '/contents.html'
    routes[root / 'chapters/README.md'] = '/contents.html'
    reading = [e for e in entries if e['kind'] in ('chapter', 'section')]
    for index, entry in enumerate(reading):
        entry['prev'] = {'text': reading[index-1]['title'], 'link': routes[reading[index-1]['source']]} if index else {'text': '阅读指南', 'link': '/preface.html'}
        entry['next'] = {'text': reading[index+1]['title'], 'link': routes[reading[index+1]['source']]} if index + 1 < len(reading) else {'text': '全书目录', 'link': '/contents.html'}
    for entry in entries:
        body = transform(entry['source'].read_text(), entry['source'], routes, root, destination)
        title = re.search(r'^# (.+)', body, re.M)[1].strip()
        relative_source = str(entry['source'].relative_to(root))
        meta = {'title': title, 'bookPart': entry['part'], 'bookChapter': entry['chapter'],
                'sourceUrl': GITHUB + quote(relative_source, safe='/'), 'sourcePath': relative_source,
                'prev': entry.get('prev', False), 'next': entry.get('next', False)}
        output = destination / (entry['route'] + '.md')
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text('---\n' + '\n'.join(key + ': ' + json.dumps(value, ensure_ascii=False) for key, value in meta.items()) + '\n---\n\n' + body)
    for page in ('index.md', 'contents.md'):
        shutil.copy2(root / 'website/pages' / page, destination / page)
    metadata = {
        'parts': parts,
        'counts': {'parts': len(parts), 'chapters': sum(len(p['chapters']) for p in parts), 'sections': sum(e['kind'] == 'section' for e in entries)},
        'pages': [{'route': '/' + e['route'] + '.html', 'source': str(e['source'].relative_to(root)), 'kind': e['kind']} for e in entries],
        'images': len(list((destination / 'public/images').rglob('*.*'))),
    }
    config_dir = root / 'website/.vitepress'
    config_dir.mkdir(parents=True, exist_ok=True)
    (config_dir / 'book.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2))
    print(f"生成 {len(entries)} 篇公开内容，{metadata['images']} 张图片；{metadata['counts']}。")
    return metadata

if __name__ == '__main__':
    prepare()
