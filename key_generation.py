import random
from elgamal_utils import generate_large_prime

def main():
    print("\n--- ELGAMAL KEY GENERATION ---")
    
    # 1. Generate large prime p
    p = generate_large_prime(1024)
    
    # 2. Pick a generator g
    g = random.randint(2, p - 1)
    
    # 3. Pick a private key x
    x = random.randint(2, p - 2)
    
    # 4. Calculate public key y
    y = pow(g, x, p)
    
    print("\n[+] Keys Generated Successfully!")
    print("\n--- PUBLIC KEY (Share with the Sender) ---")
    print(f"Prime (p): {p}")
    print(f"Generator (g): {g}")
    print(f"Public Value (y): {y}")
    
    print("\n--- PRIVATE KEY (Keep Secret!) ---")
    print(f"Private Value (x): {x}\n")

if __name__ == "__main__":
    main()