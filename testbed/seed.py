"""Generate genuine local calculations on explicitly synthetic inputs."""
from testbed.runner import RunRequest, run_now


def main():
    for test_id in (1, 3, 4):
        result = run_now(RunRequest(test_id=test_id))
        print(f"Test {test_id}: {result['status']} ({result['id']})")
        if result['status'] != 'completed':
            raise RuntimeError(result['error'])


if __name__ == '__main__':
    main()
