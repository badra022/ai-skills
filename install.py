#!/usr/bin/env python3
"""Restore the personal Codex library into a Linux home directory."""
import argparse
import filecmp
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
UA = 'understand-anything'
PLUGIN = UA + '-plugin'


def inventory():
    """Only install top-level entries declared in the reviewed snapshot."""
    sources = json.loads((ROOT / 'sources.json').read_text())
    paths = []
    for item in sources.values():
        if not re.fullmatch('[0-9a-f]{40}', item['commit']):
            raise ValueError('Invalid upstream revision')
        paths.extend(item['paths'] if 'paths' in item else [item['path']])
    if any(not re.fullmatch(r'(skills|references)/[a-z0-9][a-z0-9.-]*|understand-anything', p)
           for p in paths):
        raise ValueError('Unexpected package path')
    bundled = sorted((ROOT / UA / PLUGIN / 'skills').glob('*/SKILL.md'))
    regular = [ROOT / p / 'SKILL.md' for p in paths if p.startswith('skills/')]
    names = set()
    for path in regular + bundled:
        header = path.read_text().split('---', 2)[1]
        name = path.parent.name
        if (name in names or not re.search(r'^name: *' + re.escape(name) + r' *$', header, re.M)
                or not re.search(r'^description: *\S', header, re.M)):
            raise ValueError(f'Check skill metadata in {path}')
        names.add(name)
    if len(names) != 54 or len(bundled) != 10 or len(set(paths)) != len(paths):
        raise ValueError('Expected 44 standalone and 10 bundled skills')
    for p in paths:
        if not (ROOT / p / 'LICENSE').is_file():
            raise ValueError(f'Missing license for {p}')
    return paths, [p.parent.name for p in bundled]


def build(base):
    """Build from the checked-in lockfile without running dependency install hooks."""
    plugin = base / PLUGIN
    subprocess.run(['npm', 'exec', '--yes', '--package=pnpm@10.6.2', '--',
                    'pnpm', 'install', '--frozen-lockfile', '--ignore-scripts'],
                   cwd=base, check=True)
    subprocess.run(['node', 'scripts/build.mjs'], cwd=plugin / 'packages/core', check=True)
    subprocess.run(['node_modules/.bin/tsc'], cwd=plugin, check=True)
    dashboard = plugin / 'packages/dashboard'
    subprocess.run(['node_modules/.bin/tsc', '-b'], cwd=dashboard, check=True)
    subprocess.run(['node_modules/.bin/vite', 'build'], cwd=dashboard, check=True)


def same(source, target):
    # Permit extra generated files but never overwrite a different version.
    return all((target / p.relative_to(source)).is_file() and
               filecmp.cmp(p, target / p.relative_to(source), shallow=False)
               for p in source.rglob('*') if p.is_file())


def install(home, verify):
    paths, bundled = inventory()
    dest = home / '.agents'
    base = home / '.codex' / UA
    plugin = base / PLUGIN
    pairs = [(ROOT / p, base if p == UA else dest / p) for p in paths]
    links = {home / ('.' + PLUGIN): plugin}
    links.update({dest / 'skills' / n: plugin / 'skills' / n for n in bundled})
    missing = []
    for source, target in pairs:
        if not os.path.lexists(target):
            missing.append((source, target))
        elif not same(source, target):
            raise SystemExit(f'Conflicting package, left untouched: {target}')
    for link, target in links.items():
        if os.path.lexists(link) and link.resolve() != target.resolve():
            raise SystemExit(f'Conflicting link, left untouched: {link}')
    if verify and (missing or any(not link.is_dir() for link in links)):
        raise SystemExit('Installation incomplete. Run install.py to restore missing packages.')
    if not verify:
        for source, target in sorted(missing, key=lambda pair: pair[1] != base):
            target.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=target.parent) as scratch:
                staging = Path(scratch) / 'package'
                shutil.copytree(source, staging)
                if target == base:
                    build(staging)
                staging.rename(target)
        for link, target in links.items():
            if not os.path.lexists(link):
                link.symlink_to(target)
        return install(home, True)
    if not (plugin / 'packages/dashboard/dist/index.html').is_file():
        raise SystemExit('Missing Understand Anything dashboard build')
    subprocess.run(['node', '--input-type=module', '-e',
                    "await import('@understand-anything/core')"], cwd=plugin, check=True)
    print(f'Verified 54 skills and 2 design references in {home}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--home', type=Path, default=Path.home())
    parser.add_argument('--verify', action='store_true', help='Check installation without writing')
    args = parser.parse_args()
    install(args.home.resolve(), args.verify)
