# Student Portal Setup Guide

## Overview

The Student Portal allows students to view their exam results online through a web browser. The system consists of:

1. **Backend API Server** (`api_server.py`) - FastAPI-based REST API
2. **Database Manager** (`database_manager.py`) - SQLite database operations
3. **Frontend** (`student_portal.html`) - Web interface for students
4. **Portal Uploader** (`portal_uploader.py`) - Integration with scanner app

---

## Installation

### 1. Install Required Dependencies

```bash
pip install fastapi uvicorn requests
```

### 2. Verify Files

Ensure these files exist in your project directory:
- `api_server.py` - Backend API server
- `database_manager.py` - Database operations
- `student_portal.html` - Student web interface
- `portal_uploader.py` - Uploader integration

---

## Usage

### Step 1: Start the API Server

Open a terminal and run:

```bash
python api_server.py
```

You should see output like:

```
============================================================
🔑 ADMIN SECRET KEY (save this): AbCdEf123456789...
============================================================

✅ Database initialized
✅ API server ready at http://localhost:8000
📖 API docs available at http://localhost:8000/docs
```

**IMPORTANT:** Save the admin secret key! You'll need it to upload results.

### Step 2: Scan OMR Sheets

1. Open the OMR Scanner application (`scanner_v2.py`)
2. Configure your exam settings
3. Upload and scan OMR sheets as usual
4. Review the results in the scanner

### Step 3: Upload Results to Portal

In the scanner application:

1. Click **Tools → Upload to Student Portal** (or press `Ctrl+U`)
2. Enter the **Admin Secret Key** (from Step 1)
3. Enter the **Exam Date** (format: YYYY-MM-DD)
4. Click **OK** to upload

You should see a success message with:
- Number of results uploaded
- Exam ID
- Student portal URL

### Step 4: Students View Results

Students can now view their results by:

1. Opening a web browser
2. Going to: `http://localhost:8000/student_portal.html`
3. Selecting their exam
4. Entering their roll number
5. Clicking "View My Result"

---

## API Endpoints

### Public Endpoints (No Authentication)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/exams` | List all exams |
| POST | `/api/v1/result` | Get student result by roll number |
| GET | `/api/v1/exam/{exam_id}/summary` | Get exam statistics |
| GET | `/api/v1/health` | Health check |

### Admin Endpoints (Requires X-Admin-Key Header)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/admin/upload` | Upload exam results |
| DELETE | `/api/v1/admin/exam/{exam_id}` | Delete exam |

### Interactive API Documentation

Visit `http://localhost:8000/docs` for Swagger UI documentation.

---

## Database

The portal uses SQLite database (`portal_data.db`) with two tables:

### `exams` Table
- `id` - Primary key
- `exam_name` - Name of exam
- `exam_date` - Date of exam
- `total_questions` - Number of questions
- `max_score` - Maximum possible score
- `created_at` - Timestamp

### `results` Table
- `id` - Primary key
- `exam_id` - Foreign key to exams
- `roll_number` - Student roll number
- `total_score` - Student's total score
- `percentage` - Percentage score
- `correct_count` - Number of correct answers
- `incorrect_count` - Number of incorrect answers
- `skipped_count` - Number of skipped questions
- `section_scores` - JSON of section-wise scores
- `created_at` - Timestamp

---

## Configuration

### Changing API Server Port

Edit `api_server.py`, line ~410:

```python
def run_server(host: str = "0.0.0.0", port: int = 8000):
```

Change `port` to desired port number.

### Changing Database Location

Edit `database_manager.py`, line ~49:

```python
def __init__(self, db_path: str = "portal_data.db"):
```

Change `db_path` to desired location.

### CORS Configuration

For production, edit `api_server.py`, line ~73:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://yourdomain.com"],  # Specify allowed origins
    ...
)
```

---

## Deployment

### For Production Use

1. **Use a Production ASGI Server**
   ```bash
   pip install gunicorn
   gunicorn api_server:app -w 4 -k uvicorn.workers.UvicornWorker
   ```

2. **Secure Admin Key**
   - Store admin key in environment variable
   - Edit `api_server.py` line ~25:
   ```python
   ADMIN_SECRET = os.getenv('ADMIN_SECRET', secrets.token_urlsafe(32))
   ```

3. **Use HTTPS**
   - Set up reverse proxy (nginx/Apache)
   - Use SSL certificates (Let's Encrypt)

4. **Database Backup**
   - Regularly backup `portal_data.db`
   - Consider using PostgreSQL for production

5. **Update Frontend URL**
   - Edit `student_portal.html`, line ~442:
   ```javascript
   const API_BASE_URL = 'https://yourdomain.com/api/v1';
   ```

---

## Troubleshooting

### "Could not connect to the student portal API"

**Problem:** Scanner can't reach the API server

**Solutions:**
- Make sure API server is running (`python api_server.py`)
- Check the API URL in portal_uploader.py (default: `http://localhost:8000`)
- Verify no firewall is blocking port 8000

### "Invalid admin key"

**Problem:** Wrong admin key entered

**Solutions:**
- Copy the exact admin key from API server console output
- Admin key changes each time server restarts (unless configured otherwise)

### "No result found for roll number"

**Problem:** Student can't find their result

**Solutions:**
- Verify the roll number was scanned correctly
- Check if correct exam is selected
- Verify results were uploaded (check scanner logs)

### Database Locked Error

**Problem:** Multiple processes accessing database

**Solutions:**
- Only run one instance of API server
- Check for zombie processes: `ps aux | grep api_server`
- Restart the API server

---

## Features

### Student Portal Features

- ✅ Roll number-based result lookup
- ✅ Exam selection dropdown
- ✅ Total score, percentage, and rank display
- ✅ Correct/Incorrect/Skipped count
- ✅ Section-wise score breakdown
- ✅ Responsive design (mobile-friendly)
- ✅ Real-time validation

### Admin Features

- ✅ Secure admin authentication
- ✅ Batch result upload from scanner
- ✅ Multiple exam support
- ✅ Automatic statistics calculation
- ✅ Interactive API documentation

### Analytics Features

- ✅ Exam summary statistics
- ✅ Average/Highest/Lowest scores
- ✅ Student ranking system
- ✅ Top performers list

---

## Security Considerations

1. **Admin Key Protection**
   - Never share admin key publicly
   - Rotate admin key regularly
   - Use environment variables in production

2. **Data Privacy**
   - Student results are accessible only via roll number
   - No personal information exposed in API
   - Database stored locally

3. **Input Validation**
   - Roll number length restricted
   - SQL injection protected (parameterized queries)
   - Request rate limiting recommended for production

---

## Example: Manual API Usage

### Get Student Result (using curl)

```bash
curl -X POST http://localhost:8000/api/v1/result \
  -H "Content-Type: application/json" \
  -d '{"roll_number": "1234", "exam_id": 1}'
```

### Upload Results (Admin)

```bash
curl -X POST http://localhost:8000/api/v1/admin/upload \
  -H "Content-Type: application/json" \
  -H "X-Admin-Key: YOUR_ADMIN_KEY_HERE" \
  -d '{
    "exam_name": "Mid-Term Exam",
    "exam_date": "2024-01-15",
    "total_questions": 160,
    "max_score": 160,
    "results": [
      {
        "roll_number": "1234",
        "total_score": 145.0,
        "percentage": 90.625,
        "correct_count": 145,
        "incorrect_count": 10,
        "skipped_count": 5
      }
    ]
  }'
```

---

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review API documentation at `http://localhost:8000/docs`
3. Check scanner application logs in `logs/` directory
4. Verify database integrity with SQLite browser

---

## License

Part of Smart Scan OMR System
Rise Krishna Sai Polytechnic
Version 2.0
