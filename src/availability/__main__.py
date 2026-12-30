import sys

from availability import evaluate

if __name__ == "__main__":
    failures = evaluate(sys.argv[1])
    print("\n".join(failures) or "OK")
    sys.exit(1 if failures else 0)
