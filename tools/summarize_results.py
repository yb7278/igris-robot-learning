"""Recompute portfolio metrics from archived evaluations; no simulation is run."""
from pathlib import Path
import json
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]

def read(name):
    return json.loads((ROOT / 'results' / name).read_text(encoding='utf-8'))

def summary():
    baseline, final = read('speed_baseline.json'), read('speed_final.json')
    before, after = (mean(row['mae'] for row in data['rows']) for data in (baseline, final))
    selected, last = read('stability_selected.json'), read('stability_final.json')
    roll = read('roll_heldout.json')
    seated = read('seated_heldout.json')
    return {
        'evaluation_only': True,
        'speed': {'seed': final['seed'], 'conditions': len(final['rows']),
                  'baseline_mae_mps': before, 'final_mae_mps': after,
                  'reduction_percent': 100 * (before - after) / before,
                  'passed_conditions': sum(row['passed'] for row in final['rows'])},
        'stability': {name: {'count': data['count'], 'getup_rate': data['getup_success_rate'],
                           'sustained_rate': data['sustained_success_rate']}
                      for name, data in [('selected', selected), ('final', last)]},
        'roll': {name: {'count': roll[name]['count'], 'prone_rate': roll[name]['roll_success_rate'],
                       'getup_rate': roll[name]['getup_success_rate']} for name in ('selected', 'baseline')},
        'seated': [{'level': data['level'], 'count': data['count'],
                    'seat_rate': data['seat_success_rate'], 'getup_rate': data['getup_success_rate']}
                   for data in seated],
    }

if __name__ == '__main__':
    print(json.dumps(summary(), ensure_ascii=False, indent=2))
