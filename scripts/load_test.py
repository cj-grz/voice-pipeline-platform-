#!/usr/bin/env python3
import asyncio
import argparse
import time
import random
import httpx

API_URL = "http://localhost:8000"


async def make_call(client, tenant_id, stats):
    caller = f"+1{random.randint(2000000000, 9999999999)}"
    callee = f"+1{random.randint(2000000000, 9999999999)}"

    start = time.monotonic()
    try:
        resp = await client.post(
            f"{API_URL}/api/calls",
            json={"caller_number": caller, "callee_number": callee, "direction": "outbound"},
            headers={"X-Tenant-ID": tenant_id},
        )
        latency = time.monotonic() - start

        if resp.status_code == 200:
            stats["success"] += 1
            stats["latencies"].append(latency)
        else:
            stats["errors"] += 1
    except Exception:
        stats["errors"] += 1


async def run_load_test(duration, max_concurrent, ramp_steps):
    stats = {"success": 0, "errors": 0, "latencies": []}

    print(f"\n{'='*60}")
    print(f"  Voice Pipeline Load Test")
    print(f"  Duration: {duration}s | Max concurrent: {max_concurrent}")
    print(f"{'='*60}\n")

    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            resp = await client.get(f"{API_URL}/health")
            print(f"  API Status: {resp.json()['status']}\n")
        except Exception:
            print("  ERROR: API is not reachable. Start the services first.\n")
            return

        # grab tenant IDs from the API
        resp = await client.get(f"{API_URL}/api/tenants")
        tenants = resp.json()
        tenant_ids = [str(t["id"]) for t in tenants]

        if not tenant_ids:
            print("  ERROR: No tenants found. Run seed script first.\n")
            return

        start_time = time.monotonic()
        interval = duration / ramp_steps

        for step in range(ramp_steps):
            concurrent = int(max_concurrent * (step + 1) / ramp_steps)
            step_start = time.monotonic()
            elapsed = step_start - start_time

            if elapsed >= duration:
                break

            step_duration = min(interval, duration - elapsed)
            print(f"  [{elapsed:6.1f}s] Ramping to {concurrent} concurrent calls...")

            step_calls = 0
            step_end = step_start + step_duration

            while time.monotonic() < step_end:
                batch = [
                    make_call(client, random.choice(tenant_ids), stats)
                    for _ in range(concurrent)
                ]
                await asyncio.gather(*batch)
                step_calls += len(batch)
                await asyncio.sleep(0.5)

            rate = step_calls / step_duration if step_duration > 0 else 0
            recent = stats["latencies"][-step_calls:] if step_calls else []
            avg_lat = sum(recent) / len(recent) if recent else 0
            print(f"           Rate: {rate:.1f} calls/s | Avg latency: {avg_lat*1000:.0f}ms")

        total_time = time.monotonic() - start_time

    total = stats["success"] + stats["errors"]
    lats = stats["latencies"]
    avg_latency = sum(lats) / len(lats) if lats else 0
    p95 = sorted(lats)[int(len(lats) * 0.95)] if lats else 0

    print(f"\n{'='*60}")
    print(f"  Results")
    print(f"{'='*60}")
    print(f"  Total calls:    {total}")
    print(f"  Successful:     {stats['success']}")
    print(f"  Failed:         {stats['errors']}")
    print(f"  Success rate:   {stats['success']/max(total,1)*100:.1f}%")
    print(f"  Avg latency:    {avg_latency*1000:.0f}ms")
    print(f"  P95 latency:    {p95*1000:.0f}ms")
    print(f"  Duration:       {total_time:.1f}s")
    print(f"  Throughput:     {total/total_time:.1f} calls/s")
    print(f"{'='*60}\n")

    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(f"{API_URL}/api/calls/stats/summary")
            s = resp.json()
            print(f"  Active calls: {s.get('active_calls', 'N/A')}")
            print(f"  Total processed: {s.get('total_calls', 'N/A')}")
        except Exception:
            pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Voice Pipeline Load Test")
    parser.add_argument("--duration", type=int, default=30, help="Test duration in seconds")
    parser.add_argument("--max-concurrent", type=int, default=25, help="Max concurrent calls")
    parser.add_argument("--ramp-steps", type=int, default=4, help="Number of ramp-up steps")
    parser.add_argument("--url", type=str, default="http://localhost:8000", help="API URL")
    args = parser.parse_args()

    API_URL = args.url
    asyncio.run(run_load_test(args.duration, args.max_concurrent, args.ramp_steps))
