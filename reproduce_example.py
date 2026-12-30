# Standalone, minimal release runner; intentionally no full-reserve download.
import hashlib, json, os, sys
from pathlib import Path
from archive import Archive, read
from bench import run

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def main():
    require(sys.flags.optimize == 0, 'Do not disable frozen validation assertions.')
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python reproduce_example.py NEW_OUTPUT_DIRECTORY')
    root = Path(__file__).resolve().parent
    expected = json.loads((root / 'examples/expected.json').read_text())['positive']
    rows = read(root / 'examples/cmt1434_manifest.csv')
    dest = Path(sys.argv[1]).resolve()
    dest.mkdir(exist_ok=False, parents=True)
    (dest / 'cache').mkdir()
    os.chdir(dest)
    source = Archive('train')  # public index range
    for filename, details in expected['archive_ranges'].items():
        payload = source.fetch(details['start'], details['end'], filename)
        require(hashlib.sha256(payload).hexdigest() == details['sha256'], f'Byte hash mismatch: {filename}')
    g = expected['group']
    run((g, 'train', rows))
    data = json.loads((Path('results') / g / 'out.json').read_text())['data']
    digest = hashlib.sha256(json.dumps(data, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    require(digest == expected['historical_prediction_sha256'], f'Prediction mismatch: {digest}')
    print(g, 'PASS 5 methods', digest)

if __name__ == '__main__':
    main()
