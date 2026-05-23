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
        
        auth_header = flow.request.headers.get("Authorization", "")
        # Initialize swap_lat to 0
        flow.metadata["swap_lat"] = 0.0 
        
        if auth_header == "Bearer ghu_BORROWER_USER_A_DEPLETED_TOKEN_XXXX":
            t_swap_s = time.perf_counter()
            leased_token, _ = vault.process_token_swap("user_a")
            t_swap_e = time.perf_counter()
            
            flow.metadata["swap_lat"] = (t_swap_e - t_swap_s) * 1000
            if leased_token:
                flow.request.headers["Authorization"] = f"Bearer {leased_token}"

def response(flow: http.HTTPFlow) -> None:
    if "t_start" in flow.metadata:
        total_lat = (time.perf_counter() - flow.metadata["t_start"]) * 1000
        swap_lat = flow.metadata.get("swap_lat", 0)
        # Add advanced latency fields as response headers for client logging
        flow.response.headers["X-Swap-Latency-Ms"] = f"{swap_lat:.4f}"
        flow.response.headers["X-Total-Latency-Ms"] = f"{total_lat:.4f}"
        # Log to CSV (optional, for backup)
        log_to_csv({
            "scenario": "DePIN",
            "status": flow.response.status_code,
            "rtt_ms": total_lat,
            "X-Swap-Latency-Ms": f"{swap_lat:.4f}",
            "X-Total-Latency-Ms": f"{total_lat:.4f}"
        })