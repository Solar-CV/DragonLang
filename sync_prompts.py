"""Embed the default prompts and copy the standalone page to the root entry."""
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    modes = json.loads((ROOT / 'modes.json').read_text(encoding='utf-8'))
    for spec in modes.values():
        spec['prompt'] = (ROOT / spec.pop('prompt_file')).read_text(encoding='utf-8')
    embedded = json.dumps(modes, ensure_ascii=False).replace('<', r'\u003c')
    docs = ROOT / 'docs/index.html'
    html, count = re.subn(
        r'/\* MODE_SPECS \*/.*?/\* END_MODE_SPECS \*/',
        lambda _: f'/* MODE_SPECS */{embedded}/* END_MODE_SPECS */',
        docs.read_text(encoding='utf-8'),
    )
    if count != 1:
        raise ValueError('Expected one mode specification marker')
    docs.write_text(html, encoding='utf-8')
    (ROOT / 'index.html').write_text(html, encoding='utf-8')
    portraits = ROOT / 'docs' / 'characters'
    mirror = ROOT / 'characters'
    if portraits.is_dir():
        if mirror.exists():
            shutil.rmtree(mirror)
        shutil.copytree(portraits, mirror)


if __name__ == '__main__':
    main()
