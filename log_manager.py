"""
Log Manager - Handles secure, encrypted local log storage
Learning: Data encryption, file I/O, log management
"""

import os
import json
import base64
from pathlib import Path
from datetime import datetime
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LogManager:
    """
    Manages encrypted log files
    Demonstrates: encryption, key derivation, secure file handling
    """
    
    def __init__(self, log_dir="./logs", password="educational_purpose_only"):
        """
        Initialize log manager with encryption
        
        Args:
            log_dir: Directory for encrypted logs
            password: Password for encryption (in production, use env variables)
        """
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        
        # Create encryption cipher from password
        self.cipher = self._create_cipher(password)
        
        # Create a new session log file
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.current_log_file = self.log_dir / f"session_{timestamp}.enc"
        
        logger.info(f"Log Manager initialized. Log file: {self.current_log_file}")
    
    def _create_cipher(self, password):
        """
        Create encryption cipher from password using PBKDF2
        
        Learning: Key derivation, salting, symmetric encryption
        """
        # In production, salt should be random and stored with the file
        salt = b'educational_salt_2024'
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,  # High iteration count for security
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        return Fernet(key)
    
    def write_events(self, events_list):
        """
        Encrypt and write events to log file
        
        Args:
            events_list: List of event dictionaries to log
        
        Learning: Data serialization, encryption, file writing
        """
        try:
            # Convert events to JSON string, then encrypt
            json_data = json.dumps(events_list).encode()
            encrypted_data = self.cipher.encrypt(json_data)
            
            # Append encrypted data to file (each line is one batch)
            with open(self.current_log_file, 'ab') as f:
                f.write(encrypted_data + b'\n')
            
            logger.debug(f"Wrote {len(events_list)} events to log")
            
        except Exception as e:
            logger.error(f"Failed to write events: {e}")
    
    def read_events(self, log_file_path=None):
        """
        Read and decrypt events from log file
        
        Args:
            log_file_path: Path to log file (uses current session if None)
        
        Returns:
            List of all events from the log file
        
        Learning: File reading, decryption, data deserialization
        """
        file_path = log_file_path or self.current_log_file
        all_events = []
        
        try:
            with open(file_path, 'rb') as f:
                for line in f:
                    if line.strip():
                        # Decrypt each line
                        decrypted_data = self.cipher.decrypt(line.strip())
                        events = json.loads(decrypted_data)
                        all_events.extend(events)
            
            logger.info(f"Read {len(all_events)} events from {file_path}")
            
        except Exception as e:
            logger.error(f"Failed to read events: {e}")
        
        return all_events
    
    def get_log_files(self):
        """
        Get list of all encrypted log files
        
        Returns:
            List of log file paths
        """
        return sorted(self.log_dir.glob("*.enc"), reverse=True)
    
    def get_session_info(self):
        """
        Get information about current session
        
        Returns:
            Dict with session info
        
        Learning: Metadata management
        """
        return {
            'session_file': str(self.current_log_file),
            'log_directory': str(self.log_dir),
            'encryption_method': 'Fernet (AES-128-CBC + HMAC-SHA256)',
            'key_derivation': 'PBKDF2-SHA256 (100,000 iterations)'
        }