"""Fails the build unless every version marker matches and CHANGELOG has an entry for it.
Rule: single digit after the decimal (x.9 -> (x+1).0, never x.10)."""
import re, sys, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
def grab(path, pattern):
    m = re.search(pattern, (root / path).read_text(encoding='utf-8'))
    return m.group(1) if m else None

found = {
    'apps-script/Code.gs  APP_VERSION': grab('apps-script/Code.gs', r"APP_VERSION\s*=\s*'([0-9.]+)'"),
    'apps-script/Index.html APP_VERSION': grab('apps-script/Index.html', r"APP_VERSION\s*=\s*'v([0-9.]+)'"),
    'index.html meta': grab('index.html', r'<meta name="version" content="([0-9.]+)"'),
    'index.html CONFIG.VERSION': grab('index.html', r'VERSION:\s*"([0-9.]+)"'),
    'github-landing/index.html meta': grab('github-landing/index.html', r'<meta name="version" content="([0-9.]+)"'),
    'github-landing/index.html CONFIG.VERSION': grab('github-landing/index.html', r'VERSION:\s*"([0-9.]+)"'),
    'CHANGELOG.md latest entry': grab('CHANGELOG.md', r'(?m)^## v([0-9.]+)'),
}
for k, v in found.items():
    print(f'  {k:45} {v}')
versions = set(found.values())
errors = []
if None in versions:
    errors.append('a version marker is missing')
if len(versions) != 1:
    errors.append('version markers do not match')
v = next(iter(versions)) if len(versions) == 1 else None
if v and not re.fullmatch(r'\d+\.\d', v):
    errors.append(f'version {v} breaks the single-digit rule (x.9 -> (x+1).0)')
if errors:
    print('FAIL: ' + '; '.join(errors)); sys.exit(1)
print(f'OK: all markers = {v}')
pathlib.Path(root / '.version').write_text(v)  # read by the deploy job
