import hashlib
import json
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data/raw/iblend'
EXPECTED = {
    'energy_dataset.zip': (589226996, 'B5197549BD416C158DFFF56A2650B28DE991350667A745EF24FADBB4D80C07E9'),
    'IIITD_occupancy_dataset.zip': (4364867, '45F896D2DB3DFF98F59661D83F6F4555DAB6369A67C2583A51FC1D6F7199BE4C'),
    'iiitd_calender_schedule.zip': (8206, '12979DF04A6F7EA079B585DB80F122C73E9839A7472A50982027DF07D6937305'),
    'weather_comparison.zip': (47862, '7F4243DBF4A4E58D069728B393C681EC4722783159A612428A149C59FC079FFA'),
}
SOURCE = 'https://i-blend.github.io/'

def audit():
    manifest = {'dataset': 'I-BLEND', 'source_url': SOURCE, 'retrieval': 'Present before this build; retrieval date and exact archive URLs unavailable', 'archives': [], 'csv': []}
    out = RAW / 'extracted'
    out.mkdir(parents=True, exist_ok=True)
    for name, (expected_size, expected_sha) in EXPECTED.items():
        path = RAW / name
        record = {'filename': name, 'source_url': SOURCE, 'retrieval_date': None, 'exists': path.exists()}
        if not path.exists():
            record['verification'] = 'missing'; manifest['archives'].append(record); continue
        digest = hashlib.sha256()
        with path.open('rb') as stream:
            for block in iter(lambda: stream.read(8 * 1024 * 1024), b''):
                digest.update(block)
        record.update(bytes=path.stat().st_size, sha256=digest.hexdigest().upper())
        with zipfile.ZipFile(path) as archive:
            record['zip_bad_member'] = archive.testzip()
            record['members'] = [m.filename for m in archive.infolist()]
            record['verification'] = 'verified' if record['bytes'] == expected_size and record['sha256'] == expected_sha and record['zip_bad_member'] is None else 'mismatch'
            if record['verification'] == 'verified':
                for member in archive.infolist():
                    if member.is_dir() or member.filename.startswith('__MACOSX/') or Path(member.filename).name == '.DS_Store': continue
                    target = (out / member.filename).resolve()
                    if not target.is_relative_to(out.resolve()): raise ValueError('Unsafe ZIP path')
                    target.parent.mkdir(parents=True, exist_ok=True)
                    if not target.exists():
                        with archive.open(member) as src, target.open('wb') as dst:
                            import shutil; shutil.copyfileobj(src, dst)
        manifest['archives'].append(record)
    for path in out.rglob('*.csv'):
        rel = str(path.relative_to(out)).replace('\\', '/')
        info = {'file': rel}
        try:
            frame = pd.read_csv(path, usecols=lambda c: c in ('timestamp', 'Date', 'power', 'occupancy_count') or c.startswith('Unnamed:'), low_memory=False)
            if frame.shape[1] == 0:
                frame = pd.read_csv(path, low_memory=False)
            info.update(columns=list(pd.read_csv(path, nrows=0).columns), rows=len(frame))
            key = 'timestamp' if 'timestamp' in frame else 'Date' if 'Date' in frame else frame.columns[0] if 'weather_comparison/' in rel else None
            if key:
                timestamps = pd.to_datetime(frame[key], unit='s', utc=True, errors='coerce') if pd.api.types.is_numeric_dtype(frame[key]) else pd.to_datetime(frame[key], errors='coerce')
                info.update(first=str(timestamps.min()), last=str(timestamps.max()), duplicate_timestamps=int(timestamps.duplicated().sum()), invalid_timestamps=int(timestamps.isna().sum()))
                if pd.api.types.is_numeric_dtype(frame[key]):
                    diffs = pd.to_numeric(frame[key], errors='coerce').sort_values().diff()
                    info['median_interval_seconds'] = float(diffs[diffs > 0].median()) if (diffs > 0).any() else None
                    if info['median_interval_seconds']:
                        info['estimated_missing_intervals'] = int(((diffs / info['median_interval_seconds']).round() - 1).clip(lower=0).sum())
            for col in ('power', 'occupancy_count'):
                if col in frame:
                    vals = pd.to_numeric(frame[col], errors='coerce')
                    info[col + '_missing'] = int(vals.isna().sum()); info[col + '_negative'] = int((vals < 0).sum())
        except Exception as exc: info['error'] = str(exc)
        manifest['csv'].append(info)
    target = ROOT / 'data/metadata/iblend_manifest.json'; target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    return manifest

if __name__ == '__main__':
    result = audit()
    print(json.dumps({'archives': [(x['filename'], x['verification']) for x in result['archives']], 'csv_files': len(result['csv'])}, indent=2))
