import random

def is_prime(n, k=5):
    """Miller-Rabin primality test."""
    if n <= 1: return False
    if n <= 3: return True
    if n % 2 == 0: return False
    
    r, d = 0, n - 1
    while d % 2 == 0:
        r += 1
        d //= 2
        
    for _ in range(k):
        a = random.randint(2, n - 2)
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True

def generate_large_prime(bits=1024):
    """Generates a large prime number to accommodate long messages."""
    print(f"[*] Generating {bits}-bit prime number (this may take a moment)...")
    while True:
        # Generate random bits and ensure it's odd
        p = random.getrandbits(bits)
        p |= (1 << bits - 1) | 1 
        if is_prime(p):
            return p

def text_to_int(text):
    """Packs a string into a single large integer."""
    return int.from_bytes(text.encode('utf-8'), 'big')

def int_to_text(integer):
    """Unpacks a large integer back into a string."""
    try:
        byte_length = (integer.bit_length() + 7) // 8
        return integer.to_bytes(byte_length, 'big').decode('utf-8')
    except Exception:
        return "[ERROR] Decoding failed. Incorrect keys or manipulated ciphertext."