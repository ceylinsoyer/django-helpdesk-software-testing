
#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

MODE="${1:-all}"
RUN_ID=$(date +%Y%m%d-%H%M%S)
RESULT_DIR="test-results/automation/$RUN_ID"

mkdir -p "$RESULT_DIR"

run_backend() {

    echo "================================"
    echo "Running backend tests"
    echo "================================"

    uv run --group test coverage run \
        --rcfile=pyproject.toml \
        --data-file="$PWD/$RESULT_DIR/.coverage" \
        quicktest.py -v 2 academic_tests \
        2>&1 | tee "$RESULT_DIR/backend-tests.txt"

    uv run --group test coverage report \
        --rcfile=pyproject.toml \
        --data-file="$PWD/$RESULT_DIR/.coverage" \
        --precision=2 -m \
        | tee "$RESULT_DIR/backend-coverage.txt"

    uv run --group test coverage html \
        --rcfile=pyproject.toml \
        --data-file="$PWD/$RESULT_DIR/.coverage" \
        -d "$RESULT_DIR/coverage-html"
}

run_e2e() {

    echo "================================"
    echo "Running Selenium E2E tests"
    echo "================================"

    : "${E2E_USERNAME:?E2E_USERNAME is not set}"
    : "${E2E_PASSWORD:?E2E_PASSWORD is not set}"

    curl --fail --silent --max-time 10 \
        http://localhost:8080/ > /dev/null

    uv run --group test pytest \
        academic_tests/e2e/ -v -s \
        --html="$RESULT_DIR/selenium-report.html" \
        --self-contained-html \
        2>&1 | tee "$RESULT_DIR/selenium-tests.txt"
}

case "$MODE" in

    backend)
        run_backend
        ;;

    e2e)
        run_e2e
        ;;

    all)
        run_backend
        run_e2e
        ;;

    *)
        echo "Usage: $0 [backend|e2e|all]"
        exit 1
        ;;
esac

echo "================================"
echo "Selected tests completed successfully"
echo "Reports: $RESULT_DIR"
echo "================================"
