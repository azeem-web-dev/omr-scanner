"""
Portal Uploader
Handles uploading exam results to the student portal API
"""
import requests
from typing import List, Optional
from datetime import datetime
from models import ResultsManager
from config import ExamSettings
import json


class PortalUploader:
    """Uploads exam results to student portal API"""

    def __init__(self, api_url: str = "http://localhost:8000/api/v1", admin_key: Optional[str] = None):
        """
        Initialize portal uploader

        Args:
            api_url: Base URL of the portal API
            admin_key: Admin secret key for authentication
        """
        self.api_url = api_url.rstrip('/')
        self.admin_key = admin_key

    def set_admin_key(self, admin_key: str):
        """Set the admin secret key"""
        self.admin_key = admin_key

    def test_connection(self) -> bool:
        """
        Test if the API server is accessible

        Returns:
            True if server is reachable, False otherwise
        """
        try:
            response = requests.get(f"{self.api_url}/health", timeout=5)
            return response.status_code == 200
        except Exception:
            return False

    def upload_results(
        self,
        results_manager: ResultsManager,
        settings: ExamSettings,
        exam_date: Optional[str] = None
    ) -> dict:
        """
        Upload exam results to the portal

        Args:
            results_manager: ResultsManager with exam results
            settings: ExamSettings for the exam
            exam_date: Exam date (defaults to today)

        Returns:
            Response dictionary with success status and message

        Raises:
            ValueError: If admin key not set or no results to upload
            requests.RequestException: If upload fails
        """
        if not self.admin_key:
            raise ValueError("Admin key not set. Please set admin key first.")

        if not results_manager.results:
            raise ValueError("No results to upload")

        # Prepare exam date
        if exam_date is None:
            exam_date = datetime.now().strftime("%Y-%m-%d")

        # Calculate max score
        max_score = settings.total_questions * settings.marks_correct

        # Prepare results data
        results_data = []
        for result in results_manager.results:
            # Prepare section scores
            section_scores = {}
            for section in settings.sections:
                section_scores[section.name] = result.section_score(section)

            result_dict = {
                "roll_number": result.roll_number,
                "total_score": result.total_score,
                "percentage": (result.total_score / max_score * 100) if max_score > 0 else 0,
                "correct_count": result.correct_count,
                "incorrect_count": result.incorrect_count,
                "skipped_count": result.skipped_count,
                "section_scores": json.dumps(section_scores) if section_scores else None
            }
            results_data.append(result_dict)

        # Prepare upload payload
        payload = {
            "exam_name": settings.name,
            "exam_date": exam_date,
            "total_questions": settings.total_questions,
            "max_score": max_score,
            "results": results_data
        }

        # Make API request
        headers = {
            "Content-Type": "application/json",
            "X-Admin-Key": self.admin_key
        }

        response = requests.post(
            f"{self.api_url}/admin/upload",
            json=payload,
            headers=headers,
            timeout=30
        )

        # Check response
        if response.status_code == 200:
            return response.json()
        else:
            error_detail = "Unknown error"
            try:
                error_data = response.json()
                error_detail = error_data.get("detail", error_detail)
            except (ValueError, KeyError):
                error_detail = response.text

            raise requests.RequestException(
                f"Upload failed (Status {response.status_code}): {error_detail}"
            )

    def get_available_exams(self) -> List[dict]:
        """
        Get list of available exams from the portal

        Returns:
            List of exam dictionaries
        """
        response = requests.get(f"{self.api_url}/exams", timeout=10)
        response.raise_for_status()
        return response.json()

    def get_exam_summary(self, exam_id: int) -> dict:
        """
        Get summary statistics for an exam

        Args:
            exam_id: Exam ID

        Returns:
            Exam summary dictionary
        """
        response = requests.get(f"{self.api_url}/exam/{exam_id}/summary", timeout=10)
        response.raise_for_status()
        return response.json()
