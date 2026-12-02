"""Check archived file hashes and denominators, not physical reproducibility."""
from pathlib import Path
import hashlib
import json
import math
from summarize_results import ROOT, read, summary


def check():
    for entry in read('manifest.json'):
        path = (ROOT / entry['file']).resolve()
        if not path.is_relative_to(ROOT):
            raise ValueError('Manifest points outside repository')
        if hashlib.sha256(path.read_bytes()).hexdigest() != entry['sha256']:
            raise ValueError(f'Checksum mismatch: {entry["file"]}')
    before, after = read('speed_baseline.json'), read('speed_final.json')
    if before['seed'] != after['seed'] or [r['target'] for r in before['rows']] != [r['target'] for r in after['rows']]:
        raise ValueError('Speed comparisons have different conditions')
    for name in ('stability_selected.json', 'stability_final.json'):
        data = read(name)
        if data['count'] != len(data['episodes']):
            raise ValueError(f'Episode count mismatch: {name}')
    roll = read('roll_heldout.json')
    for label in ('selected', 'baseline'):
        data = roll[label]
        if data['count'] != len(data['episodes']):
            raise ValueError('Roll denominator mismatch')
        actual = sum(bool(r['getup_success']) for r in data['episodes']) / data['count']
        if not math.isclose(actual, data['getup_success_rate']):
            raise ValueError('Roll get-up rate mismatch')
    for data in read('seated_heldout.json'):
        if data['count'] != len(data['episodes']):
            raise ValueError('Seated denominator mismatch')
        for field, rate in [('getup_success', 'getup_success_rate'), ('seat_success', 'seat_success_rate')]:
            actual = sum(bool(r[field]) for r in data['episodes']) / data['count']
            if not math.isclose(actual, data[rate]):
                raise ValueError('Seated success rate mismatch')
    summary()
    print('PASS: 6 archived evaluations, hashes, comparison conditions and episode aggregates.')
    print('This checks archived evidence, not a new simulation or training run.')

if __name__ == '__main__':
    check()
