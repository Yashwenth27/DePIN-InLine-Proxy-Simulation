import time
from mitmproxy import http
from enclave_vault import SimulatedEnclaveVault

vault = SimulatedEnclaveVault()

def request(flow: http.HTTPFlow) -> None:
    # We removed the broken host string check. We only care if it's hitting our API path.
    if "/v1/engines/" in flow.request.path:
        flow.metadata["proxy_start"] = time.time()
        auth_header = flow.request.headers.get("Authorization", "")
        
        if auth_header.startswith("Bearer "):
            extracted_token = auth_header.split(" ")[1]
            
            # Detect User A's exhausted quota condition
            if extracted_token == "ghu_BORROWER_USER_A_DEPLETED_TOKEN_XXXX":
                time.sleep(0.004) # Enclave overhead emulation
                
                # Fetch next available token from the pool
                leased_token, message = vault.process_token_swap("user_a")
                
                if leased_token:
                    # FORCE DELETION AND FRESH INJECTION OF HEADERS
                    del flow.request.headers["Authorization"]
                    flow.request.headers["Authorization"] = f"Bearer {leased_token}"
                    flow.request.headers["X-DePIN-Swap"] = "True"
                    
                    print(f"[PROXY SWAP] Successfully replaced User A token with: {leased_token}")
                else:
                    print(f"[PROXY ERROR] Pool exhausted or borrower insolvent: {message}")
                    flow.response = http.Response.make(
                        429,
                        f'{{"error": "{message}"}}'.encode(),
                        {"Content-Type": "application/json"}
                    )
            else:
                print(f"[PROXY PASS] Request passed through with token: {extracted_token}")

def response(flow: http.HTTPFlow) -> None:
    if "proxy_start" in flow.metadata:
        overhead = (time.time() - flow.metadata["proxy_start"]) * 1000
        flow.response.headers["X-Proxy-Overhead-Ms"] = f"{overhead:.2f}"