"""
Checkpoint Manager for OMR Batch Processing
Handles auto-save and resume functionality for interrupted scans
"""
import json
import pickle
import time
from pathlib import Path
from typing import Optional, List
from datetime import datetime
from config import Config
from models import StudentResult


class CheckpointManager:
    """Manages checkpoint saving and recovery for batch processing"""

    CHECKPOINT_DIR = Config.CACHE_DIR / "checkpoints"
    CHECKPOINT_FILE = CHECKPOINT_DIR / "scan_checkpoint.pkl"
    CHECKPOINT_META = CHECKPOINT_DIR / "checkpoint_meta.json"
    CHECKPOINT_INTERVAL = 50  # Save every 50 sheets

    def __init__(self):
        """Initialize checkpoint manager"""
        self.CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
        self.last_save_time = time.time()

    @classmethod
    def has_checkpoint(cls) -> bool:
        """Check if a valid checkpoint exists"""
        return cls.CHECKPOINT_FILE.exists() and cls.CHECKPOINT_META.exists()

    @classmethod
    def get_checkpoint_info(cls) -> Optional[dict]:
        """Get checkpoint metadata without loading full checkpoint"""
        if not cls.has_checkpoint():
            return None

        try:
            with open(cls.CHECKPOINT_META, 'r', encoding='utf-8') as f:
                meta = json.load(f)
            return meta
        except Exception as e:
            print(f"Error reading checkpoint metadata: {e}")
            return None

    def save_checkpoint(
        self,
        results: List[StudentResult],
        processed_count: int,
        failed_count: int,
        total_sheets: int,
        current_position: int,
        exam_settings_dict: dict,
        answer_key: List[str]
    ) -> bool:
        """
        Save checkpoint with current processing state

        Args:
            results: List of StudentResult objects processed so far
            processed_count: Number of successfully processed sheets
            failed_count: Number of failed sheets
            total_sheets: Total number of sheets in batch
            current_position: Current index in processing queue
            exam_settings_dict: Serialized exam settings
            answer_key: Answer key being used

        Returns:
            True if checkpoint saved successfully
        """
        try:
            # Prepare checkpoint data
            checkpoint_data = {
                'results': results,
                'processed_count': processed_count,
                'failed_count': failed_count,
                'total_sheets': total_sheets,
                'current_position': current_position,
                'exam_settings': exam_settings_dict,
                'answer_key': answer_key,
                'timestamp': time.time()
            }

            # Save checkpoint data (binary for efficiency with large image data)
            with open(self.CHECKPOINT_FILE, 'wb') as f:
                pickle.dump(checkpoint_data, f, protocol=pickle.HIGHEST_PROTOCOL)

            # Save metadata (JSON for easy reading)
            metadata = {
                'timestamp': datetime.now().isoformat(),
                'processed_count': processed_count,
                'failed_count': failed_count,
                'total_sheets': total_sheets,
                'current_position': current_position,
                'progress_percentage': round((current_position / total_sheets) * 100, 1),
                'exam_name': exam_settings_dict.get('name', 'Unknown Exam')
            }

            with open(self.CHECKPOINT_META, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2)

            self.last_save_time = time.time()
            print(f"Checkpoint saved: {processed_count}/{total_sheets} sheets processed")
            return True

        except Exception as e:
            print(f"Error saving checkpoint: {e}")
            return False

    @classmethod
    def load_checkpoint(cls) -> Optional[dict]:
        """
        Load checkpoint data

        Returns:
            Dictionary with checkpoint data or None if loading fails
        """
        if not cls.has_checkpoint():
            return None

        try:
            with open(cls.CHECKPOINT_FILE, 'rb') as f:
                checkpoint_data = pickle.load(f)

            print(f"Checkpoint loaded: {checkpoint_data['processed_count']}/{checkpoint_data['total_sheets']} sheets")
            return checkpoint_data

        except Exception as e:
            print(f"Error loading checkpoint: {e}")
            return None

    @classmethod
    def clear_checkpoint(cls):
        """Delete checkpoint files after successful completion or user cancellation"""
        try:
            if cls.CHECKPOINT_FILE.exists():
                cls.CHECKPOINT_FILE.unlink()
            if cls.CHECKPOINT_META.exists():
                cls.CHECKPOINT_META.unlink()
            print("Checkpoint cleared")
        except Exception as e:
            print(f"Error clearing checkpoint: {e}")

    def should_save_checkpoint(self, current_position: int) -> bool:
        """
        Determine if checkpoint should be saved at current position

        Args:
            current_position: Current sheet index being processed

        Returns:
            True if checkpoint should be saved
        """
        # Save at regular intervals
        if current_position % self.CHECKPOINT_INTERVAL == 0 and current_position > 0:
            return True

        # Also save if enough time has passed (5 minutes)
        if time.time() - self.last_save_time > 300:
            return True

        return False

    @classmethod
    def get_checkpoint_age_hours(cls) -> Optional[float]:
        """Get age of checkpoint in hours"""
        meta = cls.get_checkpoint_info()
        if not meta:
            return None

        try:
            checkpoint_time = datetime.fromisoformat(meta['timestamp'])
            age = datetime.now() - checkpoint_time
            return age.total_seconds() / 3600
        except Exception:
            return None
