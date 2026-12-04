
#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

export DISPLAY="${DISPLAY:-:0}"
export E2E_USERNAME="${E2E_USERNAME:-academic_e2e}"

if [[ -z "${E2E_PASSWORD:-}" ]]; then
    read -rsp "Test account password: " E2E_PASSWORD
    echo
fi

export E2E_PASSWORD

mkdir -p test-results/automation
mkdir -p screenshots/selenium

SERVER_LOG="test-results/automation/server-$(date +%Y%m%d-%H%M%S).log"

# Check for an existing server

if curl -fsS --max-time 2 \
    http://localhost:8080/ > /dev/null 2>&1; then

    echo "Port 8080 already has a running server."
    echo "Stop the existing server before running this script."
    exit 1
fi

# Start the Django server

echo "Starting Django Helpdesk..."

.venv/bin/python manage.py runserver \
    127.0.0.1:8080 --noreload \
    > "$SERVER_LOG" 2>&1 &

SERVER_PID=$!

# Stop only the server started by this script

cleanup() {

    echo "Stopping Django server..."

    kill "$SERVER_PID" 2>/dev/null || true
    wait "$SERVER_PID" 2>/dev/null || true
}

trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

# Wait until the server is ready

READY=0

for attempt in {1..30}; do

    if ! kill -0 "$SERVER_PID" 2>/dev/null; then
        echo "Django server failed to start."
        cat "$SERVER_LOG"
        exit 1
    fi

    if curl -fsS --max-time 2 \
        http://localhost:8080/ > /dev/null 2>&1; then

        READY=1
        break
    fi

    sleep 1
done

if [[ "$READY" -ne 1 ]]; then
    echo "Django server is not ready."
    cat "$SERVER_LOG"
    exit 1
fi

echo "Django server is ready."

# Run all academic tests

echo "Starting automated test demonstration..."

bash scripts/run_tests.sh all

echo "================================"
echo "AUTOMATED DEMONSTRATION COMPLETE"
echo "Backend and Selenium tests passed."
echo "Reports: test-results/automation/"
echo "================================"
