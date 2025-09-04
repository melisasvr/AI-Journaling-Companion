import base64
from cryptography.fernet import Fernet
import os
import json
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PrivacyManager:
    def __init__(self, key_file=os.path.expanduser("~/.journal_key")):
        """Initialize PrivacyManager with a key file path."""
        self.key_file = key_file
        self.cipher_suite = None
        self._load_or_generate_key()

    def _load_or_generate_key(self):
        """Load an existing key or generate and save a new one."""
        if os.path.exists(self.key_file):
            try:
                with open(self.key_file, 'r') as f:
                    key_data = json.load(f)
                    key = base64.urlsafe_b64decode(key_data['key'].encode('utf-8'))
                    self.cipher_suite = Fernet(key)
                    logger.info("Loaded existing encryption key.")
            except (json.JSONDecodeError, ValueError, FileNotFoundError) as e:
                logger.error(f"Failed to load key file: {e}. Generating new key.")
                self._generate_and_save_key()
        else:
            self._generate_and_save_key()

    def _generate_and_save_key(self):
        """Generate a new key and save it to the key file."""
        key = Fernet.generate_key()
        self.cipher_suite = Fernet(key)
        key_data = {'key': base64.urlsafe_b64encode(key).decode('utf-8')}
        
        try:
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(self.key_file), exist_ok=True)
            
            with open(self.key_file, 'w') as f:
                json.dump(key_data, f)
            
            # Restrict permissions (Unix-like systems only)
            try:
                os.chmod(self.key_file, 0o600)
            except OSError:
                logger.warning("Could not set file permissions (Windows system?)")
            
            logger.info(f"Generated and saved new key to {self.key_file}.")
        except Exception as e:
            logger.error(f"Failed to save key file: {e}")
            raise

    def encrypt_data(self, data_string: str) -> bytes:
        """
        Encrypts a string of data using the loaded cipher suite.
        The data is encoded to bytes before encryption.
        """
        if not isinstance(data_string, str):
            raise TypeError("Input must be a string.")
        
        if self.cipher_suite is None:
            raise RuntimeError("Cipher suite not initialized.")
                
        try:
            encoded_data = data_string.encode('utf-8')
            encrypted_data = self.cipher_suite.encrypt(encoded_data)
            return encrypted_data
        except Exception as e:
            logger.error(f"Encryption failed: {e}")
            raise

    def decrypt_data(self, encrypted_bytes: bytes) -> str:
        """
        Decrypts a byte string using the loaded cipher suite.
        The decrypted bytes are then decoded back to a string.
        """
        if not isinstance(encrypted_bytes, bytes):
            raise TypeError("Input must be a byte string.")
        
        if self.cipher_suite is None:
            raise RuntimeError("Cipher suite not initialized.")
                
        try:
            decrypted_data = self.cipher_suite.decrypt(encrypted_bytes)
            return decrypted_data.decode('utf-8')
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            raise

    def encrypt_json_data(self, data_dict: dict) -> bytes:
        """Encrypt a dictionary by converting it to JSON first."""
        json_string = json.dumps(data_dict)
        return self.encrypt_data(json_string)

    def decrypt_json_data(self, encrypted_bytes: bytes) -> dict:
        """Decrypt bytes back to a dictionary."""
        json_string = self.decrypt_data(encrypted_bytes)
        return json.loads(json_string)

    def generate_new_key(self):
        """Generate a new key (for testing or reset purposes)."""
        self._generate_and_save_key()
        return self.cipher_suite

    def is_ready(self) -> bool:
        """Check if the privacy manager is ready to encrypt/decrypt."""
        return self.cipher_suite is not None

# Example usage and testing
if __name__ == "__main__":
    try:
        privacy = PrivacyManager()
        test_data = "This is a secret journal entry with sensitive information."
        
        # Test string encryption
        encrypted = privacy.encrypt_data(test_data)
        decrypted = privacy.decrypt_data(encrypted)
        
        print(f"Original: {test_data}")
        print(f"Encrypted: {encrypted}")
        print(f"Decrypted: {decrypted}")
        print(f"Match: {test_data == decrypted}")
        
        # Test JSON encryption
        test_dict = {
            "entry": "My secret thoughts",
            "mood": 8,
            "themes": ["work", "family"],
            "timestamp": "2025-01-15"
        }
        
        encrypted_dict = privacy.encrypt_json_data(test_dict)
        decrypted_dict = privacy.decrypt_json_data(encrypted_dict)
        
        print(f"\nOriginal dict: {test_dict}")
        print(f"Decrypted dict: {decrypted_dict}")
        print(f"Dict match: {test_dict == decrypted_dict}")
        
    except Exception as e:
        print(f"Error during testing: {e}")