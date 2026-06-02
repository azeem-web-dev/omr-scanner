"""
Student Portal API Server
FastAPI-based backend for students to view their exam results online

Features:
- RESTful API for result queries
- Roll number-based authentication
- Admin API for uploading results
- JSON response format
- CORS support for web frontend
"""
from fastapi import FastAPI, HTTPException, Depends, status, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
import secrets
import hashlib
from pathlib import Path
import uvicorn

from database_manager import DatabaseManager, ExamRecord, ResultRecord


# ===== Configuration =====
API_VERSION = "1.0.0"
ADMIN_SECRET = secrets.token_urlsafe(32)  # Generate secure admin key on startup
print(f"\n{'='*60}")
print(f"🔑 ADMIN SECRET KEY (save this): {ADMIN_SECRET}")
print(f"{'='*60}\n")


# ===== Pydantic Models =====
class StudentQueryRequest(BaseModel):
    """Request model for student result query"""
    roll_number: str = Field(..., min_length=1, max_length=20)
    exam_id: Optional[int] = None


class StudentResultResponse(BaseModel):
    """Response model for student results"""
    roll_number: str
    exam_name: str
    exam_date: str
    total_score: float
    max_score: float
    percentage: float
    correct_count: int
    incorrect_count: int
    skipped_count: int
    total_questions: int
    rank: Optional[int] = None
    section_scores: Optional[dict] = None


class UploadExamRequest(BaseModel):
    """Request model for uploading exam results"""
    exam_name: str
    exam_date: str
    total_questions: int
    max_score: float
    results: List[dict]  # List of student results


class ExamSummaryResponse(BaseModel):
    """Response model for exam summary"""
    exam_id: int
    exam_name: str
    exam_date: str
    total_students: int
    average_score: float
    highest_score: float
    lowest_score: float


# ===== FastAPI App =====
app = FastAPI(
    title="OMR Student Portal API",
    description="API for students to view their OMR exam results",
    version=API_VERSION
)

# CORS middleware for web frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database manager
db_manager = DatabaseManager()


# ===== Dependency: Admin Authentication =====
def verify_admin_key(x_admin_key: str = Header(...)):
    """Verify admin secret key from request header"""
    if x_admin_key != ADMIN_SECRET:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid admin key"
        )
    return True


# ===== Public Endpoints =====
@app.get("/", response_class=HTMLResponse)
async def root():
    """Welcome page with API info"""
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>OMR Student Portal API</title>
        <style>
            body {{ font-family: 'Segoe UI', Arial, sans-serif; margin: 40px; background: #f5f5f5; }}
            .container {{ max-width: 800px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
            h1 {{ color: #0D6EFD; }}
            .endpoint {{ background: #f8f9fa; padding: 15px; margin: 10px 0; border-radius: 5px; border-left: 4px solid #0D6EFD; }}
            .method {{ display: inline-block; padding: 3px 8px; border-radius: 3px; font-weight: bold; margin-right: 10px; }}
            .get {{ background: #28a745; color: white; }}
            .post {{ background: #fd7e14; color: white; }}
            code {{ background: #e9ecef; padding: 2px 6px; border-radius: 3px; }}
            .admin-note {{ background: #fff3cd; padding: 15px; border-radius: 5px; margin: 20px 0; border: 1px solid #ffc107; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🎓 OMR Student Portal API</h1>
            <p>Version: {API_VERSION}</p>
            <p>Welcome to the OMR Student Portal API. Use the endpoints below to interact with the system.</p>

            <h2>📚 Public Endpoints</h2>

            <div class="endpoint">
                <span class="method get">GET</span>
                <strong>/api/v1/exams</strong>
                <p>List all available exams</p>
            </div>

            <div class="endpoint">
                <span class="method post">POST</span>
                <strong>/api/v1/result</strong>
                <p>Get student result by roll number</p>
                <p><strong>Body:</strong> <code>{{"roll_number": "1234", "exam_id": 1}}</code></p>
            </div>

            <div class="endpoint">
                <span class="method get">GET</span>
                <strong>/api/v1/exam/{{exam_id}}/summary</strong>
                <p>Get exam summary statistics</p>
            </div>

            <h2>🔐 Admin Endpoints (Requires X-Admin-Key header)</h2>

            <div class="endpoint">
                <span class="method post">POST</span>
                <strong>/api/v1/admin/upload</strong>
                <p>Upload exam results (admin only)</p>
            </div>

            <div class="admin-note">
                <strong>⚠️ Admin Access Required:</strong> Use the admin secret key printed in the server console when making admin API calls.
                Include it in the <code>X-Admin-Key</code> header.
            </div>

            <h2>📖 Documentation</h2>
            <p>Interactive API docs available at:</p>
            <ul>
                <li><a href="/docs">Swagger UI</a></li>
                <li><a href="/redoc">ReDoc</a></li>
            </ul>

            <p style="margin-top: 30px; color: #6c757d; font-size: 14px;">
                Powered by FastAPI | Rise Krishna Sai Polytechnic
            </p>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)


@app.get("/api/v1/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": API_VERSION,
        "timestamp": datetime.now().isoformat()
    }


@app.get("/api/v1/exams", response_model=List[ExamSummaryResponse])
async def list_exams():
    """List all available exams"""
    try:
        exams = db_manager.get_all_exams()
        return [
            ExamSummaryResponse(
                exam_id=exam.id,
                exam_name=exam.exam_name,
                exam_date=exam.exam_date,
                total_students=db_manager.get_exam_student_count(exam.id),
                average_score=db_manager.get_exam_average_score(exam.id),
                highest_score=db_manager.get_exam_highest_score(exam.id),
                lowest_score=db_manager.get_exam_lowest_score(exam.id)
            )
            for exam in exams
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching exams: {str(e)}")


@app.post("/api/v1/result", response_model=StudentResultResponse)
async def get_student_result(query: StudentQueryRequest):
    """Get student result by roll number"""
    try:
        # If no exam_id specified, get the latest exam
        if query.exam_id is None:
            latest_exam = db_manager.get_latest_exam()
            if not latest_exam:
                raise HTTPException(status_code=404, detail="No exams found")
            exam_id = latest_exam.id
        else:
            exam_id = query.exam_id

        # Get result
        result = db_manager.get_result_by_roll(exam_id, query.roll_number)
        if not result:
            raise HTTPException(
                status_code=404,
                detail=f"No result found for roll number {query.roll_number}"
            )

        # Get exam info
        exam = db_manager.get_exam_by_id(exam_id)
        if not exam:
            raise HTTPException(status_code=404, detail="Exam not found")

        # Calculate rank
        rank = db_manager.get_student_rank(exam_id, query.roll_number)

        # Parse section scores
        import json
        section_scores = None
        if result.section_scores:
            try:
                section_scores = json.loads(result.section_scores)
            except (json.JSONDecodeError, ValueError, TypeError):
                pass

        return StudentResultResponse(
            roll_number=result.roll_number,
            exam_name=exam.exam_name,
            exam_date=exam.exam_date,
            total_score=result.total_score,
            max_score=exam.max_score,
            percentage=result.percentage,
            correct_count=result.correct_count,
            incorrect_count=result.incorrect_count,
            skipped_count=result.skipped_count,
            total_questions=exam.total_questions,
            rank=rank,
            section_scores=section_scores
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching result: {str(e)}")


@app.get("/api/v1/exam/{exam_id}/summary", response_model=ExamSummaryResponse)
async def get_exam_summary(exam_id: int):
    """Get summary statistics for an exam"""
    try:
        exam = db_manager.get_exam_by_id(exam_id)
        if not exam:
            raise HTTPException(status_code=404, detail="Exam not found")

        return ExamSummaryResponse(
            exam_id=exam.id,
            exam_name=exam.exam_name,
            exam_date=exam.exam_date,
            total_students=db_manager.get_exam_student_count(exam_id),
            average_score=db_manager.get_exam_average_score(exam_id),
            highest_score=db_manager.get_exam_highest_score(exam_id),
            lowest_score=db_manager.get_exam_lowest_score(exam_id)
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching summary: {str(e)}")


# ===== Admin Endpoints =====
@app.post("/api/v1/admin/upload")
async def upload_results(
    data: UploadExamRequest,
    is_admin: bool = Depends(verify_admin_key)
):
    """Upload exam results (admin only)"""
    try:
        # Create exam record
        exam_id = db_manager.create_exam(
            exam_name=data.exam_name,
            exam_date=data.exam_date,
            total_questions=data.total_questions,
            max_score=data.max_score
        )

        # Insert results
        for result_data in data.results:
            db_manager.insert_result(
                exam_id=exam_id,
                roll_number=result_data['roll_number'],
                total_score=result_data['total_score'],
                percentage=result_data['percentage'],
                correct_count=result_data['correct_count'],
                incorrect_count=result_data['incorrect_count'],
                skipped_count=result_data['skipped_count'],
                section_scores=result_data.get('section_scores')
            )

        return {
            "success": True,
            "exam_id": exam_id,
            "total_results": len(data.results),
            "message": f"Successfully uploaded {len(data.results)} results for exam '{data.exam_name}'"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error uploading results: {str(e)}")


@app.delete("/api/v1/admin/exam/{exam_id}")
async def delete_exam(
    exam_id: int,
    is_admin: bool = Depends(verify_admin_key)
):
    """Delete an exam and all its results (admin only)"""
    try:
        success = db_manager.delete_exam(exam_id)
        if not success:
            raise HTTPException(status_code=404, detail="Exam not found")

        return {
            "success": True,
            "message": f"Exam {exam_id} deleted successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting exam: {str(e)}")


# ===== Startup/Shutdown Events =====
@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    db_manager.initialize_db()
    print("✅ Database initialized")
    print(f"✅ API server ready at http://localhost:8000")
    print(f"📖 API docs available at http://localhost:8000/docs")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    db_manager.close()
    print("✅ Database connection closed")


# ===== Run Server =====
def run_server(host: str = "0.0.0.0", port: int = 8000):
    """Run the API server"""
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    run_server()
