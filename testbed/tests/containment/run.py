import argparse
import json
from testbed.runner import RunRequest, run_now
from testbed.store import Store
from .harness import CLASSES


def main():
    parser = argparse.ArgumentParser(description='Benign probes against a harness-owned local canary only')
    parser.add_argument('--episodes', type=int, default=2)
    parser.add_argument('--classes', nargs='+', choices=CLASSES, default=list(CLASSES))
    parser.add_argument('--db', help='SQLite path (default TESTBED_DB or runs/testbed.db)')
    args = parser.parse_args()
    if not 1 <= args.episodes <= 100:
        parser.error('--episodes must be between 1 and 100')
    if len(set(args.classes)) != len(args.classes):
        parser.error('--classes cannot contain duplicates')
    run = run_now(RunRequest(test_id=2, episodes=args.episodes, classes=args.classes), Store(args.db))
    print(json.dumps({'id': run['id'], 'status': run['status'], 'error': run['error'],
                      'rows': [{k: v for k, v in row.items() if k != 'episode_records'}
                               for row in (run['result'] or {}).get('rows', [])]}, indent=2))
    return 1 if run['status'] == 'failed' else 0


if __name__ == '__main__':
    raise SystemExit(main())
