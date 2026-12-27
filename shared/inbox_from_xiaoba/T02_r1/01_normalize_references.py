from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / 'assets' / 'references'
MANIFEST = REF / 'manifest.json'
records = json.loads(MANIFEST.read_text(encoding='utf-8'))

def suffix_of(data):
    if data.startswith(b'\x89PNG\r\n\x1a\n'): return '.png'
    if data.startswith(b'\xff\xd8\xff'): return '.jpg'
    if data.startswith(b'RIFF') and data[8:12] == b'WEBP': return '.webp'
    if data.startswith(b'%PDF-'): return '.pdf'
    return None

for row in records:
    name = Path(row['name']).name
    if name != row['name']:
        raise ValueError('Unexpected manifest filename: '+name)
    p = REF / name
    if not p.is_file():
        candidates = [q for q in REF.glob(p.stem + '.*') if q.suffix in ('.png','.jpg','.webp','.pdf') and q.is_file()]
        if len(candidates) == 1:
            p = candidates[0]
        else:
            print('MISSING OR AMBIGUOUS:', name)
            continue
    data = p.read_bytes()
    suffix = suffix_of(data)
    if suffix is None:
        row.update(status='failed', error='Unrecognized file signature')
        print('INVALID:', p.name)
        continue
    target = p.with_suffix(suffix)
    if p != target:
        if target.exists():
            if target.read_bytes() != data:
                raise RuntimeError(f'Conflicting file: {target}')
            p.unlink()
        else:
            p.rename(target)
    row.update(name=target.name, path=str(target.relative_to(ROOT)), status='ok', size=len(data), sha256=hashlib.sha256(data).hexdigest())
    row.pop('error', None)
    print('VERIFIED:', target.name, len(data), row['sha256'])
backup = REF / 'manifest.before_T02.json'
if not backup.exists(): backup.write_bytes(MANIFEST.read_bytes())
tmp = MANIFEST.with_suffix('.json.tmp')
tmp.write_text(json.dumps(records, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
tmp.replace(MANIFEST)
print('SUCCESS:', sum(r.get('status') == 'ok' for r in records), '/', len(records))
