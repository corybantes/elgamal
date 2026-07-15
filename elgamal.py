import tkinter as tk
from tkinter import ttk, messagebox
import tkinter.scrolledtext as st
import random
import time
import threading

# ==========================================
# 1. ELGAMAL MATHEMATICAL CORE
# ==========================================

def is_prime(n, k=5):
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
        if x == 1 or x == n - 1: continue
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1: break
        else: return False
    return True

def generate_large_prime(bits):
    while True:
        p = random.getrandbits(bits)
        # Ensure the highest and lowest bits are set to maintain bit length and ensure it's odd
        p |= (1 << bits - 1) | 1 
        if is_prime(p): return p

def text_to_int(text):
    return int.from_bytes(text.encode('utf-8'), 'big')

def int_to_text(integer):
    try:
        byte_length = (integer.bit_length() + 7) // 8
        return integer.to_bytes(byte_length, 'big').decode('utf-8')
    except Exception:
        return "[ERROR] Decoding failed. Ciphertext or keys are invalid."

# ==========================================
# 2. GRAPHICAL USER INTERFACE
# ==========================================

class ElGamalApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ElGamal Cryptosystem - Professional Edition")
        # Increased baseline window size significantly for larger output boxes
        self.geometry("1100x950")
        self.configure(bg="#f8f9fa")
        self.minsize(900, 850)
        
        self.data = {
            "p": "", "g": "", "x": "", "y": "",
            "message": "", "m_int": "", "k": "", "c1": "", "c2": "",
            "s": "", "decrypted_message": "",
            "enc_time": 0.0, "dec_time": 0.0, "gen_time": 0.0
        }
        
        self.workflow = []
        self.current_step = 0
        
        # Modern Styling
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TFrame', background="#f8f9fa")
        style.configure('Card.TFrame', background="#ffffff", borderwidth=1, relief="solid")
        style.configure('TLabel', background="#ffffff", font=("Segoe UI", 11))
        style.configure('MainBg.TLabel', background="#f8f9fa", font=("Segoe UI", 11))
        style.configure('Header.TLabel', font=("Segoe UI", 22, "bold"), foreground="#2b2d42", background="#f8f9fa")
        style.configure('SubHeader.TLabel', font=("Segoe UI", 16, "bold"), foreground="#14213d", background="#ffffff")
        style.configure('Primary.TButton', font=("Segoe UI", 11, "bold"), background="#3a86ff", foreground="white")
        style.configure('Secondary.TButton', font=("Segoe UI", 10), background="#e9ecef", foreground="#495057")
        
        self.container = ttk.Frame(self)
        self.container.pack(fill="both", expand=True, padx=20, pady=20)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)
        
        self.frames = {}
        for F in (ModeSelectionFrame, KeyGenFrame, EncryptFrame, TransmissionFrame, DecryptFrame, ResultsFrame):
            page_name = F.__name__
            frame = F(parent=self.container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")
            
        self.show_frame("ModeSelectionFrame")

    def show_frame(self, page_name):
        frame = self.frames[page_name]
        frame.tkraise()
        if hasattr(frame, 'on_show'):
            frame.on_show()

    def next_step(self):
        self.current_step += 1
        if self.current_step < len(self.workflow):
            self.show_frame(self.workflow[self.current_step])
        else:
            self.show_frame("ResultsFrame")

    def prev_step(self):
        if self.current_step > 0:
            self.current_step -= 1
            self.show_frame(self.workflow[self.current_step])
        else:
            self.show_frame("ModeSelectionFrame")

    def copy_to_clip(self, text):
        self.clipboard_clear()
        self.clipboard_append(text)
        self.update()
        messagebox.showinfo("Copied", "Data copied to clipboard!")

# --- UI COMPONENT HELPERS ---
def create_scroll_text(parent, height=4, bg="#f1f3f5", fg="black", font_size=11):
    txt = st.ScrolledText(parent, height=height, wrap=tk.WORD, font=("Consolas", font_size), bg=bg, fg=fg)
    return txt

# --- FRAMES ---

class ModeSelectionFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        ttk.Label(self, text="ElGamal Simulation Suite", style="Header.TLabel").pack(pady=(60, 10))
        ttk.Label(self, text="Select your operation flow:", style="MainBg.TLabel").pack(pady=10)
        
        self.mode_var = tk.StringVar(value="all")
        modes = [
            ("Full Suite (Key Gen \u2192 Encrypt \u2192 Transmit \u2192 Decrypt)", "all"),
            ("Phase 1: Key Generation Only", "keygen"),
            ("Phase 2: Encryption Only", "encrypt"),
            ("Phase 3: Decryption Only", "decrypt")
        ]
        
        card = ttk.Frame(self, style="Card.TFrame", padding=40)
        card.pack(pady=20, fill="x", padx=150)
        
        for text, mode in modes:
            ttk.Radiobutton(card, text=text, variable=self.mode_var, value=mode).pack(anchor="w", pady=12)
            
        ttk.Button(self, text="Launch Simulation", style="Primary.TButton", command=self.set_workflow, padding=10).pack(pady=40)

    def set_workflow(self):
        mode = self.mode_var.get()
        if mode == "all":
            self.controller.workflow = ["KeyGenFrame", "EncryptFrame", "TransmissionFrame", "DecryptFrame", "ResultsFrame"]
        elif mode == "keygen":
            self.controller.workflow = ["KeyGenFrame", "ResultsFrame"]
        elif mode == "encrypt":
            self.controller.workflow = ["EncryptFrame", "ResultsFrame"]
        elif mode == "decrypt":
            self.controller.workflow = ["DecryptFrame", "ResultsFrame"]
            
        self.controller.current_step = 0
        self.controller.show_frame(self.controller.workflow[0])

class KeyGenFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        nav_frame = ttk.Frame(self, style="Card.TFrame")
        nav_frame.pack(fill="x", pady=(0, 15))
        ttk.Button(nav_frame, text="← Back", style="Secondary.TButton", command=self.controller.prev_step).pack(side="left", padx=10, pady=10)
        ttk.Label(nav_frame, text="Phase 1: Receiver Key Generation", style="SubHeader.TLabel").pack(side="left", padx=15)

        content = ttk.Frame(self, style="Card.TFrame", padding=20)
        content.pack(fill="both", expand=True)
        content.columnconfigure(1, weight=1)
        
        ttk.Label(content, text="Target Prime Security (Bits):").grid(row=0, column=0, sticky="w", pady=5)
        self.bit_var = tk.StringVar(value="512")
        options = ["8 (Single Char)", "16", "32", "64", "128", "256", "512", "1024", "2048"]
        ttk.Combobox(content, textvariable=self.bit_var, values=options, state="readonly", width=18, font=("Segoe UI", 11)).grid(row=0, column=1, sticky="w", pady=5)
        
        ttk.Label(content, text="Custom Prime (p) [Optional]:").grid(row=1, column=0, sticky="nw", pady=5)
        self.entry_p = create_scroll_text(content, height=2)
        self.entry_p.grid(row=1, column=1, sticky="ew", pady=5)
        
        ttk.Button(content, text="Generate Cryptographic Identity", style="Primary.TButton", command=self.generate, padding=5).grid(row=2, column=0, columnspan=2, pady=15)
        
        # Educational Output for Math - HEIGHT INCREASED
        self.edu_out = create_scroll_text(content, height=12, bg="#2c3e50", fg="#4af626", font_size=12)
        self.edu_out.grid(row=3, column=0, columnspan=2, sticky="ew", pady=10)

        # Result output grouping - HEIGHT INCREASED
        result_frame = ttk.Frame(content, style="Card.TFrame")
        result_frame.grid(row=4, column=0, columnspan=2, sticky="ew", pady=10)
        result_frame.columnconfigure(1, weight=1)
        
        ttk.Label(result_frame, text="Public Parameters (Share p, g, y):", font=("Segoe UI", 11, "bold")).grid(row=0, column=0, sticky="nw", pady=10, padx=10)
        self.out_public = create_scroll_text(result_frame, height=8)
        self.out_public.grid(row=0, column=1, sticky="ew", pady=10, padx=10)
        
        ttk.Label(result_frame, text="Private Key (Keep Secret x):", font=("Segoe UI", 11, "bold"), foreground="#d63031").grid(row=1, column=0, sticky="nw", pady=10, padx=10)
        self.out_private = create_scroll_text(result_frame, height=4)
        self.out_private.grid(row=1, column=1, sticky="ew", pady=10, padx=10)
        
        self.next_btn = ttk.Button(self, text="Next Phase →", style="Primary.TButton", command=self.controller.next_step, state="disabled", padding=8)
        self.next_btn.pack(pady=10)

    def generate(self):
        start_time = time.perf_counter()
        p_str = self.entry_p.get(1.0, tk.END).strip()
        
        try:
            if p_str:
                p = int(p_str)
                if not is_prime(p): 
                    messagebox.showerror("Math Error", "The provided 'p' is not a prime number."); return
            else:
                bits_selection = self.bit_var.get()
                bits = int(bits_selection.split(" ")[0])
                p = generate_large_prime(bits)
                
            g = random.randint(2, p - 1)
            x = random.randint(2, p - 2)
            y = pow(g, x, p)
            
        except ValueError:
            messagebox.showerror("Input Error", "Inputs must be valid integers."); return

        gen_time = time.perf_counter() - start_time
        self.controller.data["gen_time"] = gen_time
        self.controller.data.update({"p": p, "g": g, "x": x, "y": y})
        
        edu_text = f"[*] 1. PRIME NUMBER SELECTION (p):\n    p = {p}\n\n"
        edu_text += f"[*] 2. GENERATOR SELECTION (g):\n    g = {g}\n\n"
        edu_text += f"[*] 3. PRIVATE KEY GENERATION (x):\n    Randomly selected x where 1 < x < p-1\n    x = {x}\n\n"
        edu_text += f"[*] 4. PUBLIC KEY COMPUTATION (y):\n    y = (g^x) mod p\n    y = ({g}^{x}) mod {p}\n    y = {y}\n\n"
        edu_text += f"[+] KEY GENERATION COMPLETED IN: {gen_time:.6f} seconds."
        
        self.edu_out.delete(1.0, tk.END)
        self.edu_out.insert(tk.END, edu_text)
        
        public_block = f"Prime (p):\n{p}\n\nGenerator (g):\n{g}\n\nPublic Key (y):\n{y}"
        self.out_public.delete(1.0, tk.END)
        self.out_public.insert(tk.END, public_block)
        
        self.out_private.delete(1.0, tk.END)
        self.out_private.insert(tk.END, str(x))
        
        self.next_btn.config(state="normal")


class EncryptFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        nav_frame = ttk.Frame(self, style="Card.TFrame")
        nav_frame.pack(fill="x", pady=(0, 15))
        ttk.Button(nav_frame, text="← Back", style="Secondary.TButton", command=self.controller.prev_step).pack(side="left", padx=10, pady=10)
        ttk.Label(nav_frame, text="Phase 2: Sender Encryption", style="SubHeader.TLabel").pack(side="left", padx=15)

        content = ttk.Frame(self, style="Card.TFrame", padding=20)
        content.pack(fill="both", expand=True)
        content.columnconfigure(1, weight=1)
        
        ttk.Label(content, text="Secret Message:").grid(row=0, column=0, sticky="nw", pady=5)
        self.entry_msg = create_scroll_text(content, height=3)
        self.entry_msg.grid(row=0, column=1, sticky="ew", pady=5)
        
        ttk.Label(content, text="Receiver's Public y:").grid(row=1, column=0, sticky="nw", pady=5)
        self.entry_y = create_scroll_text(content, height=2)
        self.entry_y.grid(row=1, column=1, sticky="ew", pady=5)
        
        ttk.Label(content, text="Shared Prime (p):").grid(row=2, column=0, sticky="nw", pady=5)
        self.entry_p = create_scroll_text(content, height=2)
        self.entry_p.grid(row=2, column=1, sticky="ew", pady=5)
        
        ttk.Label(content, text="Generator (g):").grid(row=3, column=0, sticky="nw", pady=5)
        self.entry_g = ttk.Entry(content, font=("Consolas", 12))
        self.entry_g.grid(row=3, column=1, sticky="ew", pady=5, ipady=4)

        ttk.Label(content, text="Random Key (k) [Optional]:").grid(row=4, column=0, sticky="nw", pady=5)
        self.entry_k = ttk.Entry(content, font=("Consolas", 12))
        self.entry_k.grid(row=4, column=1, sticky="ew", pady=5, ipady=4)

        ttk.Button(content, text="Lock & Encrypt", style="Primary.TButton", command=self.encrypt, padding=5).grid(row=5, column=0, columnspan=2, pady=15)
        
        # Educational Output - HEIGHT INCREASED
        self.edu_out = create_scroll_text(content, height=14, bg="#2c3e50", fg="#4af626", font_size=12)
        self.edu_out.grid(row=6, column=0, columnspan=2, sticky="ew", pady=10)
        
        self.next_btn = ttk.Button(self, text="Transmit Ciphertext →", style="Primary.TButton", command=self.controller.next_step, state="disabled", padding=8)
        self.next_btn.pack(pady=10)

    def on_show(self):
        if self.controller.data["y"]:
            self.entry_y.delete(1.0, tk.END); self.entry_y.insert(tk.END, str(self.controller.data["y"]))
            self.entry_p.delete(1.0, tk.END); self.entry_p.insert(tk.END, str(self.controller.data["p"]))
            self.entry_g.delete(0, tk.END); self.entry_g.insert(0, str(self.controller.data["g"]))
        self.edu_out.delete(1.0, tk.END)

    def encrypt(self):
        msg = self.entry_msg.get(1.0, tk.END).strip()
        if not msg: messagebox.showerror("Error", "Message cannot be empty."); return
        
        try:
            y = int(self.entry_y.get(1.0, tk.END).strip())
            p = int(self.entry_p.get(1.0, tk.END).strip())
            g = int(self.entry_g.get().strip())
        except ValueError:
            messagebox.showerror("Error", "Keys (y, p, g) must be integers."); return

        m_int = text_to_int(msg)
        if m_int >= p:
            req_bits = m_int.bit_length()
            messagebox.showerror("Length Error", f"Your message is too long!\n\nRequired minimum prime bits: {req_bits + 10}\nCurrent prime bits: {p.bit_length()}\n\nPlease generate a larger prime or shorten the message.")
            return

        start_time = time.perf_counter()
        
        k_str = self.entry_k.get().strip()
        if k_str:
            try:
                k = int(k_str)
                if k <= 1 or k >= p - 1:
                    messagebox.showerror("Error", "'k' must be between 1 and p-1"); return
            except ValueError:
                messagebox.showerror("Error", "'k' must be an integer"); return
        else:
            k = random.randint(2, p - 2)

        c1 = pow(g, k, p)
        c2 = (m_int * pow(y, k, p)) % p
        
        enc_time = time.perf_counter() - start_time
        self.controller.data["enc_time"] = enc_time
        self.controller.data.update({"message": msg, "m_int": m_int, "c1": c1, "c2": c2, "p": p, "k": k}) 
        
        edu_text = f"[*] 1. TEXT MAPPED TO INTEGER:\n    M = {m_int}\n\n"
        edu_text += f"[*] 2. CALCULATING CIPHERTEXT 1:\n    C1 = (g^k) mod p\n    C1 = ({g}^{k}) mod {p}\n    C1 = {c1}\n\n"
        edu_text += f"[*] 3. CALCULATING CIPHERTEXT 2:\n    C2 = (M * y^k) mod p\n    C2 = ({m_int} * {y}^{k}) mod {p}\n    C2 = {c2}\n\n"
        edu_text += f"[+] ENCRYPTION COMPLETED IN: {enc_time:.6f} seconds."
        
        self.edu_out.delete(1.0, tk.END)
        self.edu_out.insert(tk.END, edu_text)
        
        self.next_btn.config(state="normal")


class TransmissionFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        self.content = ttk.Frame(self, style="Card.TFrame", padding=60)
        self.content.pack(expand=True)
        
        self.status_lbl = ttk.Label(self.content, text="Initializing Network Transfer...", font=("Segoe UI", 18, "bold"), background="#ffffff")
        self.status_lbl.pack(pady=40)
        
        self.progress = ttk.Progressbar(self.content, orient="horizontal", length=600, mode="determinate")
        self.progress.pack(pady=30)
        
    def on_show(self):
        self.progress['value'] = 0
        self.status_lbl.config(text="Transmitting Ciphertext (C1, C2) from Node A to Node B...")
        self.controller.update_idletasks()
        threading.Thread(target=self.simulate_network).start()

    def simulate_network(self):
        for i in range(101):
            time.sleep(0.02) 
            self.progress['value'] = i
            self.controller.update_idletasks()
        
        self.status_lbl.config(text="Intercepted at Node B! Handing off to Decryption...")
        time.sleep(1)
        self.controller.next_step()


class DecryptFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        nav_frame = ttk.Frame(self, style="Card.TFrame")
        nav_frame.pack(fill="x", pady=(0, 15))
        ttk.Button(nav_frame, text="← Back", style="Secondary.TButton", command=self.controller.prev_step).pack(side="left", padx=10, pady=10)
        ttk.Label(nav_frame, text="Phase 3: Receiver Decryption", style="SubHeader.TLabel").pack(side="left", padx=15)

        content = ttk.Frame(self, style="Card.TFrame", padding=20)
        content.pack(fill="both", expand=True)
        content.columnconfigure(1, weight=1)
        
        ttk.Label(content, text="Ciphertext 1 (C1):").grid(row=0, column=0, sticky="nw", pady=5)
        self.entry_c1 = create_scroll_text(content, height=3)
        self.entry_c1.grid(row=0, column=1, sticky="ew", pady=5)
        
        ttk.Label(content, text="Ciphertext 2 (C2):").grid(row=1, column=0, sticky="nw", pady=5)
        self.entry_c2 = create_scroll_text(content, height=3)
        self.entry_c2.grid(row=1, column=1, sticky="ew", pady=5)
        
        ttk.Label(content, text="Private Key (x):").grid(row=2, column=0, sticky="nw", pady=5)
        self.entry_x = create_scroll_text(content, height=2)
        self.entry_x.grid(row=2, column=1, sticky="ew", pady=5)
        
        ttk.Label(content, text="Shared Prime (p):").grid(row=3, column=0, sticky="nw", pady=5)
        self.entry_p = create_scroll_text(content, height=2)
        self.entry_p.grid(row=3, column=1, sticky="ew", pady=5)

        ttk.Button(content, text="Unlock & Decrypt", style="Primary.TButton", command=self.decrypt, padding=5).grid(row=4, column=0, columnspan=2, pady=15)
        
        # Educational Output - HEIGHT INCREASED
        self.edu_out = create_scroll_text(content, height=14, bg="#2c3e50", fg="#4af626", font_size=12)
        self.edu_out.grid(row=5, column=0, columnspan=2, sticky="ew", pady=10)

        self.next_btn = ttk.Button(self, text="View Final Simulation Report →", style="Primary.TButton", command=self.controller.next_step, state="disabled", padding=8)
        self.next_btn.pack(pady=10)

    def on_show(self):
        if self.controller.data["c1"]:
            self.entry_c1.delete(1.0, tk.END); self.entry_c1.insert(tk.END, str(self.controller.data["c1"]))
            self.entry_c2.delete(1.0, tk.END); self.entry_c2.insert(tk.END, str(self.controller.data["c2"]))
        if self.controller.data["x"]:
            self.entry_x.delete(1.0, tk.END); self.entry_x.insert(tk.END, str(self.controller.data["x"]))
            self.entry_p.delete(1.0, tk.END); self.entry_p.insert(tk.END, str(self.controller.data["p"]))
        self.edu_out.delete(1.0, tk.END)

    def decrypt(self):
        try:
            c1 = int(self.entry_c1.get(1.0, tk.END).strip())
            c2 = int(self.entry_c2.get(1.0, tk.END).strip())
            x = int(self.entry_x.get(1.0, tk.END).strip())
            p = int(self.entry_p.get(1.0, tk.END).strip())
        except ValueError:
            messagebox.showerror("Error", "All inputs must be valid integers."); return

        start_time = time.perf_counter()
        
        s = pow(c1, x, p)
        try:
            s_inverse = pow(s, -1, p)
        except ValueError:
            messagebox.showerror("Error", "Modular inverse failed. The keys or ciphertext are invalid."); return
            
        m_int = (c2 * s_inverse) % p
        dec_msg = int_to_text(m_int)
        
        dec_time = time.perf_counter() - start_time
        self.controller.data["dec_time"] = dec_time
        self.controller.data.update({"s": s, "decrypted_message": dec_msg})
        
        edu_text = f"[*] 1. CALCULATING SHARED SECRET (S):\n    S = (C1^x) mod p\n    S = ({c1}^{x}) mod {p}\n    S = {s}\n\n"
        edu_text += f"[*] 2. CALCULATING MODULAR INVERSE (S^-1):\n    S^-1 mod p = {s_inverse}\n\n"
        edu_text += f"[*] 3. RECOVERING INTEGER MESSAGE (M):\n    M = (C2 * S^-1) mod p\n    M = ({c2} * {s_inverse}) mod {p}\n    M = {m_int}\n\n"
        edu_text += f"[*] 4. UNPACKING INTEGER TO TEXT:\n    '{dec_msg}'\n\n"
        edu_text += f"[+] DECRYPTION COMPLETED IN: {dec_time:.6f} seconds."
        
        self.edu_out.delete(1.0, tk.END)
        self.edu_out.insert(tk.END, edu_text)
        
        self.next_btn.config(state="normal")


class ResultsFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        ttk.Label(self, text="End-to-End Execution Report", style="Header.TLabel").pack(pady=20)
        
        # Results text box handles expansion naturally, but font size is increased
        self.results_txt = st.ScrolledText(self, bg="#1e1e1e", fg="#ffffff", font=("Consolas", 12))
        self.results_txt.pack(pady=10, padx=20, fill="both", expand=True)
        
        ttk.Button(self, text="Restart Simulation", style="Primary.TButton", command=self.restart, padding=10).pack(pady=20)

    def on_show(self):
        d = self.controller.data
        self.results_txt.config(state="normal")
        self.results_txt.delete(1.0, tk.END)
        
        report = "="*90 + "\n"
        report += " ELGAMAL SIMULATION METRICS\n"
        report += "="*90 + "\n\n"
        
        if d['gen_time'] > 0:
            report += f"[+] PHASE 1: KEY GENERATION\n"
            report += f"    Execution Time : {d['gen_time']:.6f} seconds\n"
            report += f"    Prime (p) Bits : {d['p'].bit_length() if isinstance(d['p'], int) else 'N/A'} bits\n"
            report += "-"*90 + "\n\n"
            
        if d['enc_time'] > 0:
            report += f"[+] PHASE 2: ENCRYPTION (Node A)\n"
            report += f"    Original Text  : '{d['message']}'\n"
            report += f"    Random Key (k) : {d['k']}\n"
            report += f"    Execution Time : {d['enc_time']:.6f} seconds\n\n"
            report += f"    --- FULL CIPHERTEXT ---\n"
            report += f"    C1 = {d['c1']}\n\n"
            report += f"    C2 = {d['c2']}\n"
            report += "-"*90 + "\n\n"
            
        if d['dec_time'] > 0:
            report += f"[+] PHASE 3: DECRYPTION (Node B)\n"
            report += f"    Decrypted Text : '{d['decrypted_message']}'\n"
            report += f"    Execution Time : {d['dec_time']:.6f} seconds\n"
            report += "-"*90 + "\n\n"
            
        if d['message'] and d['decrypted_message']:
            status = "SUCCESS" if d['message'] == d['decrypted_message'] else "FAILED"
            report += f"[*] INTEGRITY CHECK: {status}\n"
            report += "="*90 + "\n"
            
        self.results_txt.insert(tk.END, report)
        self.results_txt.config(state="disabled")

    def restart(self):
        for key in self.controller.data.keys():
            self.controller.data[key] = "" if isinstance(self.controller.data[key], str) else 0.0
        self.controller.show_frame("ModeSelectionFrame")

if __name__ == "__main__":
    app = ElGamalApp()
    app.mainloop()