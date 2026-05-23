import os
import time
import asyncio
import aiohttp
import csv

TARGET_URL = "http://127.0.0.1:8080/v1/engines/copilot-codex/completions"
PROXY_URL = "http://127.0.0.1:8081"
OUTPUT_PATH = "data/raw/simulation_telemetry.csv"

async def execute_request(session, run_id, scenario_mode, use_proxy):
    headers = {
        "Authorization": "Bearer ghu_BORROWER_USER_A_DEPLETED_TOKEN_XXXX", 
        "Content-Type": "application/json"
    }
    proxy = PROXY_URL if use_proxy else None
    start_time = time.time()
    
    try:
        async with session.post(TARGET_URL, json={"prompt": "test"}, headers=headers, proxy=proxy, timeout=5) as resp:
            rtt = (time.time() - start_time) * 1000
            overhead = float(resp.headers.get("X-Proxy-Overhead-Ms", 0.0))
            return [run_id, scenario_mode, resp.status, rtt, overhead]
    except Exception:
        return [run_id, scenario_mode, 500, 0.0, 0.0]

async def main():
    os.makedirs("data/raw", exist_ok=True)
    with open(OUTPUT_PATH, "w", newline="") as f:
        csv.writer(f).writerow(["timestamp", "scenario", "status_code", "rtt_ms", "proxy_overhead_ms"])

    async with aiohttp.ClientSession() as session:
        # WIPE SERVER CACHE CLEAN
        await session.post(TARGET_URL, headers={"X-Reset-State": "True"})
        
        print("[!] Running Baseline (Direct to Server) - Expecting 5 Success, 7 Fails...")
        baseline_tasks = [execute_request(session, time.time(), "Baseline_Centralized", False) for _ in range(12)]
        baseline_results = await asyncio.gather(*baseline_tasks)
        
        print("[!] Running DePIN Overlay (Routed Through mitmproxy) - Expecting 12 Successes...")
        depin_tasks = [execute_request(session, time.time(), "DePIN_Proxy_Overlay", True) for _ in range(12)]
        depin_results = await asyncio.gather(*depin_tasks)
        
        with open(OUTPUT_PATH, "a", newline="") as f:
            csv.writer(f).writerows(baseline_results + depin_results)
            
    print(f"[✓] Data saved to {OUTPUT_PATH}")

if __name__ == '__main__':
    asyncio.run(main())