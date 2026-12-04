
import os
import csv
import math
import time
import statistics

from datetime import datetime
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse

import requests


BASE_URL = "http://localhost:8080"

TOTAL_REQUESTS = 30
CONCURRENCY_LEVELS = [1, 5, 10]

RESULT_DIR = Path("test-results/performance")
RESULT_DIR.mkdir(parents=True, exist_ok=True)

RUN_ID = datetime.now().strftime("%Y%m%d-%H%M%S")


def get_authenticated_cookies():

    with requests.Session() as session:

        login_url = BASE_URL + "/login/?next=/dashboard/"

        response = session.get(login_url, timeout=15)
        response.raise_for_status()

        csrf_token = session.cookies.get("csrftoken")

        assert csrf_token, "CSRF cookie not found"

        response = session.post(
            login_url,
            data={
                "username": os.environ["E2E_USERNAME"],
                "password": os.environ["E2E_PASSWORD"],
                "csrfmiddlewaretoken": csrf_token,
                "next": "/dashboard/"
            },
            headers={"Referer": login_url},
            timeout=15
        )

        assert response.status_code == 200

        assert urlparse(response.url).path == "/dashboard/", (
            "Dashboard login failed"
        )

        assert session.cookies.get("sessionid")

        print("Authenticated session prepared.")

        return session.cookies.get_dict()


def send_request(url, cookies, request_id):

    start = time.perf_counter()

    status = 0
    error = ""
    success = False

    try:

        response = requests.get(
            url,
            cookies=cookies,
            timeout=15,
            allow_redirects=False
        )

        status = response.status_code
        success = status == 200

        if not success:
            error = f"HTTP {status}"

    except requests.RequestException as exc:

        error = type(exc).__name__

    elapsed_ms = (
        time.perf_counter() - start
    ) * 1000

    return {
        "request_id": request_id,
        "status": status,
        "response_time_ms": round(elapsed_ms, 3),
        "success": success,
        "error": error
    }


def percentile(values, p):

    ordered = sorted(values)

    index = math.ceil(
        len(ordered) * p / 100
    ) - 1

    return ordered[max(0, index)]


def run_benchmark(test_id, name, url, concurrency, cookies):

    print(
        f"\n[{test_id}] {name} | "
        f"Concurrency: {concurrency}"
    )

    # Warm-up requests are not included in measurements.
    for i in range(2):

        warmup = send_request(url, cookies, i)

        assert warmup["success"], (
            f"Warm-up failed: {warmup['error']}"
        )

    start = time.perf_counter()

    with ThreadPoolExecutor(
        max_workers=concurrency
    ) as executor:

        results = list(
            executor.map(
                lambda i: send_request(url, cookies, i),
                range(1, TOTAL_REQUESTS + 1)
            )
        )

    duration = time.perf_counter() - start

    successful = [
        result for result in results
        if result["success"]
    ]

    times = [
        result["response_time_ms"]
        for result in successful
    ]

    failures = len(results) - len(successful)

    summary = {
        "test_id": test_id,
        "page": name,
        "concurrency": concurrency,
        "total_requests": len(results),
        "successful_requests": len(successful),
        "failed_requests": failures,
        "average_ms": round(statistics.mean(times), 3)
            if times else None,
        "minimum_ms": min(times) if times else None,
        "maximum_ms": max(times) if times else None,
        "p95_ms": percentile(times, 95)
            if times else None,
        "throughput_rps": round(len(results) / duration, 3),
        "error_rate_percent": round(
            failures / len(results) * 100, 2
        ),
        "duration_seconds": round(duration, 3)
    }

    raw_path = RESULT_DIR / f"{RUN_ID}-{test_id}-raw.csv"

    with raw_path.open("w", newline="") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(results[0].keys())
        )

        writer.writeheader()
        writer.writerows(results)

    for key, value in summary.items():

        print(f"{key}: {value}")

    return summary


def main():

    authenticated_cookies = get_authenticated_cookies()

    targets = [
        ("Homepage", BASE_URL + "/", {}),
        (
            "Dashboard",
            BASE_URL + "/dashboard/",
            authenticated_cookies
        )
    ]

    summaries = []
    test_number = 1

    for name, url, cookies in targets:

        for concurrency in CONCURRENCY_LEVELS:

            summary = run_benchmark(
                f"PERF-{test_number:03d}",
                name,
                url,
                concurrency,
                cookies
            )

            summaries.append(summary)
            test_number += 1

    summary_path = (
        RESULT_DIR / f"{RUN_ID}-summary.csv"
    )

    with summary_path.open("w", newline="") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(summaries[0].keys())
        )

        writer.writeheader()
        writer.writerows(summaries)

    print("\nPerformance benchmark completed.")
    print("Summary saved:", summary_path)


if __name__ == "__main__":
    main()
