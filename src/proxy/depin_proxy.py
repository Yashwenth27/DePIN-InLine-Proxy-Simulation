import time
import csv
import os
from mitmproxy import http
from enclave_vault import SimulatedEnclaveVault

# Initialize the vault
vault = SimulatedEnclaveVault()

def log_to_csv(data_dict):
    path = 'data/raw/stress_test_results.csv'
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fieldnames = ['scenario', 'status', 'rtt_ms', 'X-Swap-Latency-Ms', 'X-Total-Latency-Ms']
    
    file_exists = os.path.isfile(path)
    
    with open(path, 'a', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        
        # Fill missing values with 0 if they weren't captured
        row = {k: data_dict.get(k, 0) for k in fieldnames}
        writer.writerow(row)

def request(flow: http.HTTPFlow) -> None:
    if "/v1/engines/" in flow.request.path:
        flow.metadata["t_start"] = time.perf_counter()
        flow.metadata["t_proxy_received"] = time.time()
        auth_header = flow.request.headers.get("Authorization", "")
        # Initialize swap_lat to 0
        flow.metadata["swap_lat"] = 0.0
        flow.metadata["t_swap_start"] = time.time()
        if auth_header == "Bearer ghu_BORROWER_USER_A_DEPLETED_TOKEN_XXXX":
            t_swap_s = time.perf_counter()
            leased_token, _ = vault.process_token_swap("user_a")
            t_swap_e = time.perf_counter()
            flow.metadata["swap_lat"] = (t_swap_e - t_swap_s) * 1000
            flow.metadata["t_swap_end"] = time.time()
            if leased_token:
                flow.request.headers["Authorization"] = f"Bearer {leased_token}"
        else:
            flow.metadata["t_swap_end"] = time.time()

def response(flow: http.HTTPFlow) -> None:
    if "t_start" in flow.metadata:
        t_proxy_received = flow.metadata.get("t_proxy_received", None)
        t_swap_start = flow.metadata.get("t_swap_start", None)
        t_swap_end = flow.metadata.get("t_swap_end", None)
        t_server_start = time.time()
        # Proxy forwards to server and waits for response (simulate timing)
        # (We don't have direct hooks, so we use response time as end)
        t_server_end = time.time()
        total_lat = (time.perf_counter() - flow.metadata["t_start"]) * 1000
        swap_lat = flow.metadata.get("swap_lat", 0)
        # Estimate server latency as total minus swap
        server_lat = max(0, total_lat - swap_lat)
        # Proxy processing time (excluding swap and server):
        proxy_processing = max(0, (t_swap_start - t_proxy_received) * 1000 if t_proxy_received and t_swap_start else 0)
        # Add all as response headers
        flow.response.headers["X-Swap-Latency-Ms"] = f"{swap_lat:.4f}"
        flow.response.headers["X-Total-Latency-Ms"] = f"{total_lat:.4f}"
        flow.response.headers["X-Server-Latency-Ms"] = f"{server_lat:.4f}"
        flow.response.headers["X-Proxy-Processing-Ms"] = f"{proxy_processing:.4f}"
        # Log to CSV (optional, for backup)
        log_to_csv({
            "scenario": "DePIN",
            "status": flow.response.status_code,
            "rtt_ms": total_lat,
            "X-Swap-Latency-Ms": f"{swap_lat:.4f}",
            "X-Total-Latency-Ms": f"{total_lat:.4f}",
            "X-Server-Latency-Ms": f"{server_lat:.4f}",
            "X-Proxy-Processing-Ms": f"{proxy_processing:.4f}"
        })