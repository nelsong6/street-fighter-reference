"""The site's check, the declared check `site` in ci/checks.json: every page's local links and
inline scripts, and the game data the pages read, agree. GitHub Pages publishes main from
GitHub's mirror (.github/workflows/pages.yml)."""
import json
import subprocess
import tempfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

root = Path.cwd()
class Page(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.source, self.script, self.inline = source, False, []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        for attr in ('src', 'href'):
            value = attrs.get(attr)
            if not value:
                continue
            url = urlsplit(value)
            if url.scheme or url.netloc or not url.path:
                continue
            target = (self.source.parent / unquote(url.path)).resolve()
            assert target.is_relative_to(root), (self.source, value)
            if target.is_dir():
                target /= 'index.html'
            assert target.is_file(), (self.source, value)
        if tag == 'script' and 'src' not in attrs:
            self.script, self.inline = True, []
    def handle_data(self, data):
        if self.script:
            self.inline.append(data)
    def handle_endtag(self, tag):
        if tag == 'script' and self.script:
            with tempfile.NamedTemporaryFile(suffix='.js', mode='w') as script:
                script.write(''.join(self.inline))
                script.flush()
                subprocess.run(['node', '--check', script.name], check=True)
            self.script = False

pages = [root / 'index.html', *root.glob('sf6/**/index.html')]
assert len(pages) >= 4
assert (root / '.nojekyll').is_file()
for page in pages:
    Page(page).feed(page.read_text())
documents = {p: json.loads(p.read_text()) for p in root.glob('sf6/data/**/*.json')}
latest = documents[root / 'sf6/data/latest.json']
build = root / 'sf6/data' / latest['build']
assert documents[build / 'drive-rush.json']['build'] == latest['build']
index = documents[build / 'juggles/index.json']
assert index['build'] == latest['build']
assert index['characters']
for character, metadata in index['characters'].items():
    data = documents[build / 'juggles' / (character + '.json')]
    assert data['character'] == character
    assert len(data['moves']) == metadata['moves'], character
print(f'Validated {len(pages)} pages and {len(documents)} data files')
