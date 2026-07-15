import random
from elgamal_utils import text_to_int

def main():
    print("\n--- ELGAMAL ENCRYPTION ---")
    print("Please enter the Receiver's Public Key parameters:")
    
    try:
        p = int(input("Enter Prime (p): "))
        g = int(input("Enter Generator (g): "))
        y = int(input("Enter Public Value (y): "))
    except ValueError:
        print("[!] Invalid input. Must be integers.")
        return

    message = input("\nEnter the message you want to encrypt: ")
    m_int = text_to_int(message)
    
    if m_int >= p:
        print("[!] Message is too long for this prime size. Shorten the message.")
        return

    # User choice for k parameter
    print("\nThe algorithm requires a random integer 'k'.")
    choice = input("Do you want to provide your own 'k'? (y/n): ").lower()
    
    if choice == 'y':
        try:
            k = int(input(f"Enter a random integer k (1 < k < {p-1}): "))
            if k <= 1 or k >= p - 1:
                print("[!] Invalid k value. Must be between 1 and p-1.")
                return
        except ValueError:
            print("[!] Invalid input. Aborting.")
            return
    else:
        print("[*] Generating a secure random 'k' for you...")
        k = random.randint(2, p - 2)
        
    print(f"[*] Using k = {k}")
    
    # Calculate Ciphertext C1 and C2
    c1 = pow(g, k, p)
    c2 = (m_int * pow(y, k, p)) % p
    
    print("\n[+] Encryption Complete!")
    print("\n--- CIPHERTEXT (Send this to the Receiver) ---")
    print(f"C1: {c1}")
    print(f"C2: {c2}\n")

if __name__ == "__main__":
    main()