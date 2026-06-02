"""
License Verification System
Handles license validation, caching, and Supabase integration
"""
import os
import hashlib
import base64
from datetime import datetime, timezone
from pathlib import Path
import requests
from PyQt6.QtWidgets import QDialog, QFormLayout, QLabel, QLineEdit, QDialogButtonBox, QMessageBox
from PyQt6.QtCore import Qt
from config import Config


class LicenseManager:
    """Manages license validation and caching with encryption"""

    @staticmethod
    def _encrypt_simple(data: str) -> str:
        """Simple XOR encryption for cache (not production-grade, but better than plaintext)"""
        key = "SmartScanOMR2025"
        encrypted = ''.join(chr(ord(c) ^ ord(key[i % len(key)])) for i, c in enumerate(data))
        return base64.b64encode(encrypted.encode()).decode()

    @staticmethod
    def _decrypt_simple(encrypted_data: str) -> str:
        """Decrypt cached license"""
        try:
            key = "SmartScanOMR2025"
            decoded = base64.b64decode(encrypted_data.encode()).decode()
            return ''.join(chr(ord(c) ^ ord(key[i % len(key)])) for i, c in enumerate(decoded))
        except Exception:
            return ""

    @classmethod
    def cache_license(cls, license_key: str):
        """Cache license key with simple encryption"""
        try:
            Config.ensure_directories()
            encrypted = cls._encrypt_simple(license_key)
            with open(Config.LICENSE_CACHE_FILE, 'w', encoding='utf-8') as f:
                f.write(encrypted)
            # Set file permissions (Unix only)
            if os.name != 'nt':
                os.chmod(Config.LICENSE_CACHE_FILE, 0o600)
        except Exception as e:
            print(f"[License Cache] Failed to cache: {e}")

    @classmethod
    def read_cached_license(cls) -> str:
        """Read and decrypt cached license"""
        if Config.LICENSE_CACHE_FILE.exists():
            try:
                with open(Config.LICENSE_CACHE_FILE, 'r', encoding='utf-8') as f:
                    encrypted = f.read().strip()
                return cls._decrypt_simple(encrypted)
            except Exception as e:
                print(f"[License Cache] Failed to read: {e}")
        return ""

    @classmethod
    def clear_cache(cls):
        """Clear cached license"""
        try:
            if Config.LICENSE_CACHE_FILE.exists():
                Config.LICENSE_CACHE_FILE.unlink()
        except Exception as e:
            print(f"[License Cache] Failed to clear: {e}")

    @staticmethod
    def verify_license_remote(license_key: str) -> tuple[bool, str]:
        """
        Verify license key against Supabase backend
        Returns: (is_valid, message)
        """
        supabase_url, supabase_key = Config.get_supabase_config()

        if not supabase_url or not supabase_key:
            # Fallback: Allow offline mode if no credentials configured
            return True, "Running in offline mode (no license server configured)"

        try:
            # Query Supabase REST API
            url = f"{supabase_url.rstrip('/')}/rest/v1/licenses"
            params = {
                'select': 'id,license_key,active,expires_at,meta',
                'license_key': f"eq.{license_key}"
            }
            headers = {
                'apikey': supabase_key,
                'Authorization': f"Bearer {supabase_key}",
                'Accept': 'application/json'
            }

            response = requests.get(url, headers=headers, params=params, timeout=10)

            if response.status_code != 200:
                return False, f"Server error: {response.status_code}"

            data = response.json()
            if not data:
                return False, "License key not found"

            license_record = data[0]

            # Check if active
            if not license_record.get('active', False):
                return False, "License is inactive"

            # Check expiration
            expires_at = license_record.get('expires_at')
            if expires_at:
                try:
                    expiry_date = datetime.fromisoformat(expires_at.replace('Z', '+00:00'))
                    if expiry_date < datetime.now(timezone.utc):
                        return False, f"License expired on {expiry_date.strftime('%Y-%m-%d')}"
                except Exception as e:
                    print(f"[License] Date parse error: {e}")

            return True, "License valid"

        except requests.exceptions.Timeout:
            return False, "License server timeout - check your internet connection"
        except requests.exceptions.ConnectionError:
            return False, "Cannot reach license server - check your internet connection"
        except requests.exceptions.RequestException as e:
            return False, f"Network error: {str(e)}"
        except Exception as e:
            return False, f"Verification error: {str(e)}"

    @classmethod
    def verify_offline(cls, license_key: str) -> tuple[bool, str]:
        """
        Simple offline verification using checksum
        WARNING: This is NOT secure - only for demo/offline use
        """
        # Simple pattern check: XXXX-XXXX-XXXX-XXXX format
        parts = license_key.split('-')
        if len(parts) != 4 or any(len(p) != 4 for p in parts):
            return False, "Invalid license key format"

        # Demo keys for testing
        demo_keys = [
            "DEMO-2025-TEST-0001",
            "RISE-POLY-2025-MAIN",
            "TEST-TEST-TEST-TEST"
        ]

        if license_key in demo_keys:
            return True, "Valid demo license (offline)"

        # For production, implement proper offline validation
        return False, "License verification requires internet connection"


class LicenseDialog(QDialog):
    """Dialog for license key entry and validation"""

    def __init__(self, parent=None, allow_skip=False):
        super().__init__(parent)
        self.setWindowTitle("License Verification")
        self.setModal(True)
        self.setMinimumWidth(500)
        self.license_key = None
        self.allow_skip = allow_skip
        self._init_ui()

    def _init_ui(self):
        layout = QFormLayout(self)

        # Header
        header = QLabel("<h3>Smart Scan OMR - License Verification</h3>")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addRow(header)

        # Info
        self.info_label = QLabel(
            "Enter your license key to continue.\n"
            "Format: XXXX-XXXX-XXXX-XXXX"
        )
        self.info_label.setWordWrap(True)
        self.info_label.setStyleSheet("color: #888; margin: 10px 0;")
        layout.addRow(self.info_label)

        # License key input
        self.license_input = QLineEdit()
        self.license_input.setPlaceholderText("XXXX-XXXX-XXXX-XXXX")
        self.license_input.textChanged.connect(self._format_license_input)
        layout.addRow("License Key:", self.license_input)

        # Status label
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: #ff5252; font-weight: 600;")
        self.status_label.setWordWrap(True)
        layout.addRow(self.status_label)

        # Offline mode option (if configured)
        supabase_url, supabase_key = Config.get_supabase_config()
        if not supabase_url or not supabase_key:
            offline_info = QLabel("⚠ No license server configured - offline mode available")
            offline_info.setStyleSheet("color: #ff9800; font-style: italic;")
            offline_info.setWordWrap(True)
            layout.addRow(offline_info)

        # Buttons
        buttons = QDialogButtonBox()
        buttons.addButton("Verify", QDialogButtonBox.ButtonRole.AcceptRole)
        buttons.addButton("Cancel", QDialogButtonBox.ButtonRole.RejectRole)

        if self.allow_skip:
            skip_btn = buttons.addButton("Skip (Demo)", QDialogButtonBox.ButtonRole.ActionRole)
            skip_btn.clicked.connect(self._skip_verification)

        buttons.accepted.connect(self._verify_and_accept)
        buttons.rejected.connect(self.reject)

        layout.addRow(buttons)

    def _format_license_input(self, text: str):
        """Auto-format license key input"""
        # Remove non-alphanumeric characters
        text = ''.join(c for c in text.upper() if c.isalnum() or c == '-')

        # Auto-insert hyphens
        if '-' not in text:
            parts = [text[i:i+4] for i in range(0, len(text), 4)]
            text = '-'.join(parts[:4])

        self.license_input.blockSignals(True)
        self.license_input.setText(text)
        self.license_input.blockSignals(False)

    def _verify_and_accept(self):
        """Verify license and accept dialog"""
        key = self.license_input.text().strip()

        if not key:
            self.status_label.setText("❌ License key is required")
            return

        # Show verifying status
        self.status_label.setText("⏳ Verifying license...")
        self.status_label.setStyleSheet("color: #ff9800; font-weight: 600;")
        QMessageBox.information(self, "Verifying", "Connecting to license server...")

        # Verify with remote server
        is_valid, message = LicenseManager.verify_license_remote(key)

        if is_valid:
            self.license_key = key
            LicenseManager.cache_license(key)
            self.status_label.setText(f"✅ {message}")
            self.status_label.setStyleSheet("color: #1e8a3e; font-weight: 600;")
            self.accept()
        else:
            self.status_label.setText(f"❌ {message}")
            self.status_label.setStyleSheet("color: #ff5252; font-weight: 600;")

            # Offer offline verification if network error
            if "network" in message.lower() or "connection" in message.lower():
                reply = QMessageBox.question(
                    self, "Network Error",
                    f"{message}\n\nWould you like to try offline verification?",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                )
                if reply == QMessageBox.StandardButton.Yes:
                    self._try_offline_verification(key)

    def _try_offline_verification(self, key: str):
        """Attempt offline license verification"""
        is_valid, message = LicenseManager.verify_offline(key)

        if is_valid:
            self.license_key = key
            LicenseManager.cache_license(key)
            self.status_label.setText(f"✅ {message}")
            self.status_label.setStyleSheet("color: #1e8a3e; font-weight: 600;")
            QMessageBox.information(self, "Success", "License verified offline!")
            self.accept()
        else:
            self.status_label.setText(f"❌ {message}")
            QMessageBox.warning(self, "Verification Failed", message)

    def _skip_verification(self):
        """Skip verification for demo mode"""
        reply = QMessageBox.question(
            self, "Demo Mode",
            "Running in demo mode without license verification.\n"
            "Some features may be limited.\n\nContinue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.license_key = "DEMO-MODE-SKIP-0000"
            self.accept()

    def get_license_key(self) -> str:
        """Return the validated license key"""
        return self.license_key or ""
