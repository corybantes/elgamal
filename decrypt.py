from elgamal_utils import int_to_text

def main():
    print("\n--- ELGAMAL DECRYPTION ---")
    print("Please enter the parameters required to unlock the message:\n")
    
    try:
        c1 = int(input("Enter Ciphertext 1 (C1): "))
        c2 = int(input("Enter Ciphertext 2 (C2): "))
        print("\n--- Authentication ---")
        p = int(input("Enter your Prime (p): "))
        x = int(input("Enter your Private Key (x): "))
    except ValueError:
        print("[!] Invalid input. Must be integers.")
        return

    print("\n[*] Decrypting message...")
    
    # Step 1: Calculate the shared secret S = (c1^x) mod p
    s = pow(c1, x, p)
    
    # Step 2: Calculate the modular inverse of S
    # In Python 3.8+, pow(base, -1, mod) calculates the modular inverse
    try:
        s_inverse = pow(s, -1, p)
    except ValueError:
        print("[!] Decryption failed. Modular inverse does not exist.")
        return
        
    # Step 3: Recover the integer message M = (C2 * S^-1) mod p
    m_int = (c2 * s_inverse) % p
    
    # Step 4: Unpack integer back to string
    decrypted_message = int_to_text(m_int)
    
    print("\n========================================")
    print(f"DECRYPTED MESSAGE: '{decrypted_message}'")
    print("========================================\n")

if __name__ == "__main__":
    main()