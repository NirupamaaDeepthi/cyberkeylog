"""
Log Viewer - Decrypt and display captured keystrokes
Learning: GUI development, data visualization, decryption
"""

import json
import base64
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from datetime import datetime
from pathlib import Path
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LogViewer:
    """GUI application for viewing encrypted keylogger logs"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Educational Keylogger - Log Viewer")
        self.root.geometry("900x650")
        
        self.cipher = None
        self.current_password = None
        
        self.setup_ui()
        self.refresh_log_list()
    
    def setup_ui(self):
        """Create the user interface"""
        
        # ---- Top Frame: Decryption ----
        top_frame = ttk.LabelFrame(self.root, text="Decryption Key", padding=10)
        top_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(top_frame, text="Password:").pack(side="left")
        self.password_var = tk.StringVar(value="educational_purpose_only")
        password_entry = ttk.Entry(top_frame, textvariable=self.password_var, show="*", width=30)
        password_entry.pack(side="left", padx=5)
        
        ttk.Button(top_frame, text="Unlock", command=self.unlock_logs).pack(side="left", padx=5)
        
        # ---- Log Selection ----
        select_frame = ttk.Frame(self.root)
        select_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(select_frame, text="Select Log File:").pack(side="left")
        self.log_list = ttk.Combobox(select_frame, width=50, state="readonly")
        self.log_list.pack(side="left", padx=5)
        self.log_list.bind('<<ComboboxSelected>>', self.on_log_selected)
        
        ttk.Button(select_frame, text="Refresh", command=self.refresh_log_list).pack(side="left", padx=5)
        
        # ---- Text Display ----
        self.text_area = scrolledtext.ScrolledText(
            self.root, wrap=tk.WORD, width=100, height=30,
            font=("Consolas", 10)
        )
        self.text_area.pack(padx=10, pady=10, fill="both", expand=True)
        
        # Configure text tags for coloring
        self.text_area.tag_config("header", font=("Arial", 12, "bold"), foreground="darkblue")
        self.text_area.tag_config("timestamp", foreground="gray")
        self.text_area.tag_config("key_normal", foreground="black")
        self.text_area.tag_config("key_special", foreground="red", font=("Consolas", 10, "bold"))
        self.text_area.tag_config("key_space", foreground="green")
        self.text_area.tag_config("error", foreground="orange")
        
        # ---- Bottom Buttons ----
        bottom_frame = ttk.Frame(self.root)
        bottom_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Button(bottom_frame, text="Clear Display", command=self.clear_display).pack(side="left", padx=5)
        ttk.Button(bottom_frame, text="Export as Text", command=self.export_log).pack(side="left", padx=5)
        
        # ---- Status Bar ----
        self.status_var = tk.StringVar(value="Ready - Enter password and click Unlock")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.pack(fill="x", side="bottom")
    
    def create_cipher(self, password):
        """Create decryption cipher from password"""
        salt = b'educational_salt_2024'
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        return Fernet(key)
    
    def unlock_logs(self):
        """Initialize decryption with password"""
        password = self.password_var.get()
        if not password:
            messagebox.showwarning("Warning", "Please enter a password")
            return
        
        try:
            self.cipher = self.create_cipher(password)
            self.current_password = password
            self.refresh_log_list()
            self.status_var.set("Decryption ready - Select a log file to view")
            messagebox.showinfo("Success", "Decryption key loaded successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create cipher: {e}")
    
    def refresh_log_list(self):
        """Refresh list of available log files"""
        log_dir = Path("./logs")
        if not log_dir.exists():
            self.status_var.set("No logs directory found")
            self.log_list['values'] = []
            return
        
        log_files = sorted(log_dir.glob("*.enc"), reverse=True)
        self.log_list['values'] = [f.name for f in log_files]
        
        if log_files:
            self.status_var.set(f"Found {len(log_files)} log file(s)")
        else:
            self.status_var.set("No log files found")
    
    def on_log_selected(self, event):
        """Handle log file selection"""
        if not self.cipher:
            messagebox.showwarning("Warning", "Please unlock with password first")
            return
        
        selected_file = self.log_list.get()
        if selected_file:
            self.display_log(selected_file)
    
    def display_log(self, filename):
        """Decrypt and display log contents"""
        log_path = Path("./logs") / filename
        self.clear_display()
        
        try:
            # Header
            self.text_area.insert(tk.END, f"=== Log File: {filename} ===\n", "header")
            self.text_area.insert(tk.END, f"Decrypted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n", "timestamp")
            
            total_events = 0
            current_line = ""
            
            with open(log_path, 'rb') as f:
                for line_num, encrypted_line in enumerate(f, 1):
                    if not encrypted_line.strip():
                        continue
                    
                    try:
                        decrypted_data = self.cipher.decrypt(encrypted_line.strip())
                        events = json.loads(decrypted_data)
                        
                        for event in events:
                            timestamp = datetime.fromisoformat(event['timestamp'])
                            time_str = timestamp.strftime("%H:%M:%S")
                            key = event.get('key', '')
                            
                            # Insert timestamp
                            self.text_area.insert(tk.END, f"[{time_str}] ", "timestamp")
                            
                            # Format key based on type
                            if key == 'Key.space':
                                self.text_area.insert(tk.END, "[SPACE]", "key_space")
                                current_line += " "
                            elif key == 'Key.enter':
                                self.text_area.insert(tk.END, "[ENTER]\n", "key_special")
                                current_line = ""
                            elif key == 'Key.backspace':
                                self.text_area.insert(tk.END, "[BACKSPACE]", "key_special")
                                current_line = current_line[:-1] if current_line else ""
                            elif key == 'Key.tab':
                                self.text_area.insert(tk.END, "[TAB]", "key_special")
                                current_line += "\t"
                            elif key.startswith('Key.'):
                                self.text_area.insert(tk.END, f"[{key}]\n", "key_special")
                            else:
                                self.text_area.insert(tk.END, f"{key}", "key_normal")
                                current_line += key
                            
                            # Add newline after each event for readability
                            if not key.startswith('Key.') or key == 'Key.enter':
                                pass
                            else:
                                self.text_area.insert(tk.END, "\n")
                            
                            total_events += 1
                    
                    except Exception as e:
                        self.text_area.insert(tk.END, f"[ERROR] Line {line_num}: {e}\n", "error")
            
            # Footer
            self.text_area.insert(tk.END, f"\n--- Total Events: {total_events} ---\n", "header")
            self.status_var.set(f"Loaded {total_events} events from {filename}")
            self.text_area.see(1.0)  # Scroll to top
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load log: {e}")
    
    def clear_display(self):
        """Clear the text display area"""
        self.text_area.delete(1.0, tk.END)
    
    def export_log(self):
        """Export displayed log to a text file"""
        content = self.text_area.get(1.0, tk.END)
        if not content.strip():
            messagebox.showwarning("Warning", "No content to export")
            return
        
        try:
            export_dir = Path("./logs")
            export_path = export_dir / f"export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            
            with open(export_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            self.status_var.set(f"Exported to {export_path}")
            messagebox.showinfo("Success", f"Log exported to:\n{export_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export: {e}")


def main():
    """Entry point for the viewer application"""
    root = tk.Tk()
    app = LogViewer(root)
    root.mainloop()


if __name__ == "__main__":
    main()