#!/usr/bin/env python3
import httpx
import sys

API_URL = "http://localhost:8000"

TENANTS = [
    {"name": "Acme Corp", "slug": "acme", "max_concurrent_calls": 30},
    {"name": "Globex Inc", "slug": "globex", "max_concurrent_calls": 50},
    {"name": "Initech", "slug": "initech", "max_concurrent_calls": 20},
    {"name": "Umbrella Ltd", "slug": "umbrella", "max_concurrent_calls": 40},
]


def main():
    client = httpx.Client(timeout=10.0)

    try:
        resp = client.get(f"{API_URL}/health")
        print(f"API status: {resp.json()['status']}")
    except Exception:
        print("API is not reachable. Start the services first.")
        sys.exit(1)

    print("\nSeeding tenants...")
    for t in TENANTS:
        try:
            resp = client.post(f"{API_URL}/api/tenants", json=t)
            if resp.status_code == 200:
                print(f"  Created: {t['name']}")
            else:
                print(f"  Skipped: {t['name']} ({resp.status_code})")
        except Exception as e:
            print(f"  Error: {t['name']} - {e}")

    print("\nDone.")


if __name__ == "__main__":
    main()
