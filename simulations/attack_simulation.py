import random
import csv


# Realistic attack simulation
class InsecureVault:
    def __init__(self):
        self.token = "SECRET_TOKEN_123"

    def attack_attempt(self):
        # Attacker tries direct access
        try:
            return self.token == "SECRET_TOKEN_123"
        except Exception:
            pass
        # Try via __dict__
        try:
            return self.__dict__.get('token', None) == "SECRET_TOKEN_123"
        except Exception:
            pass
        # Try getattr
        try:
            return getattr(self, 'token', None) == "SECRET_TOKEN_123"
        except Exception:
            pass
        return False

class TEESimulatedVault:
    def __init__(self):
        self.__token = "SECRET_TOKEN_123"  # Name mangling

    def __getattribute__(self, name):
        # Block all direct access to token
        if name in ('token', '_TEESimulatedVault__token'):
            raise AttributeError("Access denied: token is protected by TEE.")
        return object.__getattribute__(self, name)

    def attack_attempt(self):
        # Attacker tries direct access
        try:
            _ = self.token
            return True
        except Exception:
            pass
        # Try via __dict__
        try:
            return self.__dict__.get('token', None) == "SECRET_TOKEN_123"
        except Exception:
            pass
        # Try getattr
        try:
            return getattr(self, 'token', None) == "SECRET_TOKEN_123"
        except Exception:
            pass
        # Try name-mangled access
        try:
            return getattr(self, '_TEESimulatedVault__token', None) == "SECRET_TOKEN_123"
        except Exception:
            pass
        return False

def run_simulation(vault_class, attempts=1000):
    results = []
    for i in range(attempts):
        success = vault_class().attack_attempt()
        results.append((i, int(success)))
    return results

if __name__ == "__main__":
    attempts = 1000
    # Insecure Vault
    insecure_results = run_simulation(InsecureVault, attempts)
    with open("simulations/insecure_attack_results.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["attempt", "success"])
        writer.writerows(insecure_results)
    # TEE Vault
    tee_results = run_simulation(TEESimulatedVault, attempts)
    with open("simulations/tee_attack_results.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["attempt", "success"])
        writer.writerows(tee_results)
    print("[✓] Attack simulations complete. Results saved in simulations/.")
