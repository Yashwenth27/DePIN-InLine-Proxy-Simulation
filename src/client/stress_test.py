import asyncio
import aiohttp
import time
import csv
import os

URL = "http://127.0.0.1:8080/v1/engines/copilot-codex/completions"
PROXY = "http://127.0.0.1:8081"
OUTPUT = "data/raw/stress_test_results.csv"

async def fire(session, semaphore, name, use_proxy):
    async with semaphore:
        start = time.time()
        headers = {"Authorization": "Bearer ghu_BORROWER_USER_A_DEPLETED_TOKEN_XXXX"}
        try:
            async with session.post(URL, headers=headers, proxy=PROXY if use_proxy else None) as resp:
                status = resp.status
                rtt = (time.time() - start) * 1000
                # Try to extract advanced fields from response headers (DePIN scenario)
                swap_lat = resp.headers.get("X-Swap-Latency-Ms", None)
                total_lat = resp.headers.get("X-Total-Latency-Ms", None)
                server_lat = resp.headers.get("X-Server-Latency-Ms", None)
                proxy_proc = resp.headers.get("X-Proxy-Processing-Ms", None)
                # If not present, set to 0 (Baseline)
                swap_lat = float(swap_lat) if swap_lat is not None else 0.0
                total_lat = float(total_lat) if total_lat is not None else 0.0
                server_lat = float(server_lat) if server_lat is not None else 0.0
                proxy_proc = float(proxy_proc) if proxy_proc is not None else 0.0
                if status == 429:
                    await asyncio.sleep(2) # Simulated backoff penalty
                return [name, status, rtt, swap_lat, total_lat, server_lat, proxy_proc]
        except:
            return [name, 500, 0, 0.0, 0.0, 0.0, 0.0]

async def main():
    os.makedirs("data/raw", exist_ok=True)
    sem = asyncio.Semaphore(20)
    async with aiohttp.ClientSession() as session:
        # Reset server
        await session.post(URL, headers={"X-Reset-State": "True"})
        print("[!] Stress testing Baseline...")
        baseline = [fire(session, sem, "Baseline", False) for _ in range(100)]
        res_b = await asyncio.gather(*baseline)
        print("[!] Stress testing DePIN Overlay...")
        depin = [fire(session, sem, "DePIN", True) for _ in range(100)]
        res_d = await asyncio.gather(*depin)
        with open(OUTPUT, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["scenario", "status", "rtt_ms", "X-Swap-Latency-Ms", "X-Total-Latency-Ms", "X-Server-Latency-Ms", "X-Proxy-Processing-Ms"])
            w.writerows(res_b + res_d)
    print(f"[✓] Data saved to {OUTPUT}")

if __name__ == '__main__':
    asyncio.run(main())