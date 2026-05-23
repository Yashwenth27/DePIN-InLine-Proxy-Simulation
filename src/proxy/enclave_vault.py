import os
import json
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

class SimulatedEnclaveVault:
    def __init__(self, ledger_path=None):
        if ledger_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            self.ledger_path = os.path.join(base_dir, "config", "ledger_init.json")
        else:
            self.ledger_path = ledger_path
            
        self.enclave_key = AESGCM.generate_key(bit_length=256)
        self.aesgcm = AESGCM(self.enclave_key)
        self.nonce = os.urandom(12)
        
        with open(self.ledger_path, "r") as f:
            raw_data = json.dumps(json.load(f)).encode()
            self.encrypted_ledger_blob = self.aesgcm.encrypt(self.nonce, raw_data, None)
            
        self.lease_keys = []
        self.current_index = 0
        self._initialize_lease_pool()

    def _decrypt_vault(self):
        raw_bytes = self.aesgcm.decrypt(self.nonce, self.encrypted_ledger_blob, None)
        return json.loads(raw_bytes.decode())

    def _encrypt_vault(self, data_dict):
        raw_bytes = json.dumps(data_dict).encode()
        self.encrypted_ledger_blob = self.aesgcm.encrypt(self.nonce, raw_bytes, None)

    def _initialize_lease_pool(self):
        ledger = self._decrypt_vault()
        self.lease_keys = [k for k, v in ledger["token_leases"].items() if v["status"] == "active"]

    def process_token_swap(self, borrower_id):
        ledger = self._decrypt_vault()
        if not self.lease_keys:
            return None, "No active leases available"
            
        # Round-robin token distribution
        lease_id = self.lease_keys[self.current_index % len(self.lease_keys)]
        self.current_index += 1
        
        lease = ledger["token_leases"][lease_id]
        token = lease["token_string"]
        
        if ledger["users"][borrower_id]["balance_depi"] >= lease["rate_per_req"]:
            ledger["users"][borrower_id]["balance_depi"] -= lease["rate_per_req"]
            ledger["users"][lease["lender"]]["balance_depi"] += lease["rate_per_req"]
            self._encrypt_vault(ledger)
            return token, f"Swapped via {lease_id}"
            
        return None, "Borrower insolvent"