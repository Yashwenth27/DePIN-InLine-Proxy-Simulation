import os
import json

class SimulatedEnclaveVault:
    def __init__(self, ledger_path=None):
        # Determine path: If not provided, assume structure is src/proxy/enclave_vault.py
        # pointing to config/ledger_init.json
        if ledger_path is None:
            # Get the directory of this current file
            current_dir = os.path.dirname(os.path.abspath(__file__))
            # Move up two levels to reach the root, then into config
            ledger_path = os.path.abspath(os.path.join(current_dir, '..', '..', 'config', 'ledger_init.json'))
        
        self.ledger_path = ledger_path
        
        # Verify the file exists
        if not os.path.exists(self.ledger_path):
            raise FileNotFoundError(f"Ledger file not found at: {self.ledger_path}")

        # Load into RAM (Hot-Cache)
        with open(self.ledger_path, "r") as f:
            self.hot_state = json.load(f)
            
        self.lease_keys = [k for k, v in self.hot_state["token_leases"].items() if v["status"] == "active"]
        self.current_index = 0

    def process_token_swap(self, borrower_id):
        # Round-robin token distribution
        if not self.lease_keys:
            return None, "Pool Exhausted"
            
        lease_id = self.lease_keys[self.current_index % len(self.lease_keys)]
        self.current_index += 1
        
        lease = self.hot_state["token_leases"][lease_id]
        
        # Check balance
        if self.hot_state["users"][borrower_id]["balance_depi"] >= lease["rate_per_req"]:
            self.hot_state["users"][borrower_id]["balance_depi"] -= lease["rate_per_req"]
            return lease["token_string"], "Success"
            
        return None, "Insolvent"