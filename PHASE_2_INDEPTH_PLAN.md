# Phase 2: Advanced Question Types - In-Depth Implementation Plan

**Date:** 2025-10-17
**Status:** PLANNING
**Estimated Time:** 3-4 hours
**Target:** Industrial-grade question type support like Addmen OMR

---

## Table of Contents
1. [Current System Analysis](#current-system-analysis)
2. [Architecture Overview](#architecture-overview)
3. [Question Block Types Specification](#question-block-types-specification)
4. [Data Structure Design](#data-structure-design)
5. [Detection Algorithm Design](#detection-algorithm-design)
6. [UI Integration Plan](#ui-integration-plan)
7. [Testing Strategy](#testing-strategy)
8. [Implementation Timeline](#implementation-timeline)

---

## 1. Current System Analysis

### 1.1 Existing Code Structure

**omr_processor.py:**
- `detect_answers()` (lines 594-699): Current MCQ detection
  - Handles standard 4-option bubbles (A/B/C/D)
  - Uses contour detection + circularity filtering
  - Groups bubbles by rows (proximity-based)
  - Detects filled bubble by pixel count comparison
  - Returns: `List[str]` where each string is "A", "B", "C", "D", or "NULL"

**models.py:**
- `StudentAnswer` dataclass (lines 12-26):
  - `student_answer: str` - Currently stores single character ("A", "B", "C", "D", "NULL")
  - `correct_answer: str` - Same format
  - `is_correct: bool`
  - `marks_awarded: float`

**config.py:**
- `ExamSettings` class:
  - `total_questions: int`
  - `sections: List[Section]`
  - Subject Master integration (Phase 1)

### 1.2 Current Limitations

1. **Single Answer Type Only:** Only supports A/B/C/D single-choice
2. **Fixed Format:** Hardcoded 4 options per question
3. **No Block Metadata:** No concept of question blocks or types
4. **String-based Answers:** Cannot represent complex answers (matrices, multi-digit)
5. **No Partial Credit:** Boolean correctness only

---

## 2. Architecture Overview

### 2.1 Core Concepts

**Question Block:**
- A group of questions sharing the same format/type
- Has position (start_q, end_q)
- Has type (MCQ, Matrix, Numerical, etc.)
- Has configuration (rows, cols, options, etc.)

**Answer Format:**
- **Simple:** Single string ("A", "B", "C", "D")
- **Complex:** Structured data (matrix, multi-char, multi-select)
- **Serialization:** JSON-compatible for storage

**Detection Strategy:**
- **Type-aware detection:** Different algorithms for different block types
- **Block-based ROI:** Each block has its own detection region
- **Backward compatible:** Existing MCQ code works as-is

### 2.2 Design Principles

1. **Backward Compatibility:** Existing templates/code continue to work
2. **Extensibility:** Easy to add new question types later
3. **Type Safety:** Strong typing with enums and dataclasses
4. **Performance:** No significant slowdown for standard MCQ
5. **Modularity:** Each question type has isolated detection logic

---

## 3. Question Block Types Specification

### 3.1 Type 1: GENERAL (MCQ) - Existing ✓
**Status:** Already implemented (baseline)

**Format:**
```
Q1. [A] [B] [C] [D]
Q2. [A] [B] [C] [D]
...
```

**Answer Format:** Single char ("A", "B", "C", "D", "NULL")
**Detection:** Current `detect_answers()` method
**Scoring:** Current boolean correctness

---

### 3.2 Type 2: X-MATRIX (Matrix Matching) - NEW

**Description:** Match items from Column A with Column B

**Example:**
```
Match Column A with Column B:
A: Light       → P: Newton's law
B: Sound       → Q: Refraction
C: Heat        → R: Doppler effect
D: Electricity → S: Joule's law

Answers:
A: [P] [Q] [R] [S]
B: [P] [Q] [R] [S]
C: [P] [Q] [R] [S]
D: [P] [Q] [R] [S]
```

**Configuration:**
- `num_rows: int` - Number of items in Column A (e.g., 4 for A-D)
- `num_options: int` - Number of options per item (e.g., 4 for P-S)
- `scoring_mode: str` - "each" (per match) or "all" (all or nothing)

**Answer Format:**
```json
{
  "type": "x_matrix",
  "answers": {
    "A": "Q",
    "B": "R",
    "C": "P",
    "D": "S"
  }
}
```

**Detection Algorithm:**
```python
1. Identify matrix region
2. Group bubbles into rows (by y-coordinate)
3. Within each row, group bubbles into columns (by x-coordinate)
4. For each row (A, B, C, D):
   - Detect filled option (P, Q, R, S)
   - Store as row -> option mapping
5. Return structured answer
```

**Scoring:**
- **Each mode:** +1 for each correct match
- **All mode:** Full marks only if all matches are correct

---

### 3.3 Type 3: Y-MATRIX (True/False Matrix) - NEW

**Description:** Statement grid with True/False for each

**Example:**
```
Statement                  True  False
1. Earth is flat           [ ]   [✓]
2. Water is H2O            [✓]   [ ]
3. Sun is a planet         [ ]   [✓]
4. Speed of light is c     [✓]   [ ]
```

**Configuration:**
- `num_statements: int` - Number of statements (e.g., 4)
- `labels: List[str]` - ["True", "False"] or ["Yes", "No"]

**Answer Format:**
```json
{
  "type": "y_matrix",
  "answers": [
    "False",
    "True",
    "False",
    "True"
  ]
}
```

**Detection Algorithm:**
```python
1. Identify matrix region
2. Group bubbles into rows (one per statement)
3. Each row has 2 columns (True/False)
4. For each statement:
   - Detect which column is filled
   - Map to "True" or "False"
5. Return array of answers
```

**Scoring:** Boolean per statement

---

### 3.4 Type 4: NUMERICAL (Numerical Grid) - NEW

**Description:** Multi-digit number entry

**Example:**
```
Answer: 1234

Digit 1: [0][1][2][3][4][5][6][7][8][9]
Digit 2: [0][1][2][3][4][5][6][7][8][9]
Digit 3: [0][1][2][3][4][5][6][7][8][9]
Digit 4: [0][1][2][3][4][5][6][7][8][9]
```

**Configuration:**
- `num_digits: int` - Number of digit positions (2-6)
- `allow_decimal: bool` - Support decimal point
- `allow_negative: bool` - Support negative sign

**Answer Format:**
```json
{
  "type": "numerical",
  "value": "1234"
}
```

**Detection Algorithm:**
```python
1. Identify grid region
2. Group bubbles into rows (one per digit position)
3. Each row has 10 columns (0-9)
4. For each digit position:
   - Detect filled column (0-9)
   - Build number string left-to-right
5. Return numerical string
```

**Scoring:**
- **Exact match:** Full marks if exact
- **Tolerance mode:** Accept ±tolerance range
- **Partial credit:** Partial marks for close values

---

### 3.5 Type 5: ALPHANUMERIC (Alphanumeric Grid) - NEW

**Description:** Mixed letters and numbers

**Example:**
```
Code: A1B2

Position 1: [A-Z, 0-9]
Position 2: [A-Z, 0-9]
Position 3: [A-Z, 0-9]
Position 4: [A-Z, 0-9]
```

**Configuration:**
- `num_positions: int` - Number of character positions (2-6)
- `character_set: str` - e.g., "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
- `per_position_sets: Dict[int, str]` - Custom set per position (optional)

**Answer Format:**
```json
{
  "type": "alphanumeric",
  "value": "A1B2"
}
```

**Detection Algorithm:**
```python
1. Identify grid region
2. Group bubbles into rows (one per position)
3. Each row has N columns (based on character_set size)
4. For each position:
   - Detect filled column
   - Map to character in character_set
5. Return alphanumeric string
```

**Scoring:** Exact string match

---

## 4. Data Structure Design

### 4.1 QuestionBlockType Enum

**File:** `config.py`

```python
from enum import Enum

class QuestionBlockType(Enum):
    """Types of question blocks supported"""
    GENERAL = "general"              # Standard MCQ (A/B/C/D)
    X_MATRIX = "x_matrix"            # Matrix matching
    Y_MATRIX = "y_matrix"            # True/False matrix
    NUMERICAL = "numerical"          # Numerical grid
    ALPHANUMERIC = "alphanumeric"   # Alphanumeric grid
```

### 4.2 QuestionBlock Dataclass

**File:** `config.py`

```python
@dataclass
class QuestionBlock:
    """Configuration for a question block with specific type"""
    block_type: QuestionBlockType
    start_question: int
    end_question: int

    # Position on sheet (in mm for designer, converted to pixels for detection)
    x: float = 0.0
    y: float = 0.0
    width: float = 0.0
    height: float = 0.0

    # Type-specific configuration
    config: Dict[str, Any] = field(default_factory=dict)
    # For GENERAL: {"options_per_question": 4}
    # For X_MATRIX: {"num_rows": 4, "num_options": 4, "scoring_mode": "each"}
    # For Y_MATRIX: {"num_statements": 4, "labels": ["True", "False"]}
    # For NUMERICAL: {"num_digits": 4, "allow_decimal": False}
    # For ALPHANUMERIC: {"num_positions": 4, "character_set": "ABC...123"}

    @property
    def num_questions(self) -> int:
        return self.end_question - self.start_question + 1

    def to_dict(self) -> dict:
        return {
            'block_type': self.block_type.value,
            'start_question': self.start_question,
            'end_question': self.end_question,
            'x': self.x,
            'y': self.y,
            'width': self.width,
            'height': self.height,
            'config': self.config
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'QuestionBlock':
        return cls(
            block_type=QuestionBlockType(data['block_type']),
            start_question=data['start_question'],
            end_question=data['end_question'],
            x=data.get('x', 0.0),
            y=data.get('y', 0.0),
            width=data.get('width', 0.0),
            height=data.get('height', 0.0),
            config=data.get('config', {})
        )
```

### 4.3 Complex Answer Storage

**File:** `models.py`

```python
@dataclass
class StudentAnswer:
    """Represents a student's answer to a single question"""
    question_number: int
    student_answer: str  # For simple: "A", for complex: JSON string
    correct_answer: str
    is_correct: bool
    marks_awarded: float
    section: Optional[str] = None

    # NEW: Type information
    block_type: QuestionBlockType = QuestionBlockType.GENERAL
    answer_data: Optional[Dict[str, Any]] = None  # Parsed complex answer

    @property
    def simple_answer(self) -> str:
        """Get simple string representation (backward compatible)"""
        if self.block_type == QuestionBlockType.GENERAL:
            return self.student_answer
        elif self.answer_data:
            # For complex types, return summary
            if self.block_type == QuestionBlockType.NUMERICAL:
                return self.answer_data.get('value', 'NULL')
            elif self.block_type == QuestionBlockType.ALPHANUMERIC:
                return self.answer_data.get('value', 'NULL')
            # ... other types
        return self.student_answer
```

### 4.4 ExamSettings Integration

**File:** `config.py`

```python
class ExamSettings:
    # ... existing fields ...

    # NEW: Question blocks
    question_blocks: List[QuestionBlock] = field(default_factory=list)
    enable_advanced_blocks: bool = False  # Toggle advanced question types

    def add_question_block(self, block: QuestionBlock):
        """Add a question block"""
        self.question_blocks.append(block)

    def get_block_for_question(self, q_num: int) -> Optional[QuestionBlock]:
        """Get block containing a specific question"""
        for block in self.question_blocks:
            if block.start_question <= q_num <= block.end_question:
                return block
        return None

    def validate_blocks(self) -> List[str]:
        """Validate blocks for gaps/overlaps"""
        errors = []
        # Similar to validate_subject_allocations
        # Check for gaps, overlaps, out-of-range
        return errors
```

---

## 5. Detection Algorithm Design

### 5.1 Type-Aware Detection Dispatcher

**File:** `omr_processor.py`

```python
@staticmethod
def detect_answers_advanced(
    image: np.ndarray,
    settings: ExamSettings,
    roi_coords: Tuple[int, int, int, int]
) -> List[StudentAnswer]:
    """
    Advanced answer detection with support for multiple question types

    Args:
        image: Preprocessed image
        settings: Exam settings with question blocks
        roi_coords: Default ROI (for legacy mode)

    Returns:
        List of detected answers with type information
    """
    answers = []

    if not settings.enable_advanced_blocks or not settings.question_blocks:
        # Fallback to legacy detection
        detected = OMRProcessor.detect_answers(image, roi_coords, settings.total_questions)
        for q_num, ans in enumerate(detected, 1):
            answers.append(StudentAnswer(
                question_number=q_num,
                student_answer=ans,
                correct_answer="",  # Set later
                is_correct=False,
                marks_awarded=0.0,
                block_type=QuestionBlockType.GENERAL
            ))
        return answers

    # Process each block with type-specific detector
    for block in settings.question_blocks:
        block_answers = OMRProcessor._detect_block(image, block, settings)
        answers.extend(block_answers)

    # Sort by question number
    answers.sort(key=lambda a: a.question_number)

    return answers

@staticmethod
def _detect_block(
    image: np.ndarray,
    block: QuestionBlock,
    settings: ExamSettings
) -> List[StudentAnswer]:
    """
    Detect answers for a specific question block

    Dispatches to type-specific detector
    """
    if block.block_type == QuestionBlockType.GENERAL:
        return OMRProcessor._detect_general_block(image, block, settings)
    elif block.block_type == QuestionBlockType.X_MATRIX:
        return OMRProcessor._detect_x_matrix_block(image, block, settings)
    elif block.block_type == QuestionBlockType.Y_MATRIX:
        return OMRProcessor._detect_y_matrix_block(image, block, settings)
    elif block.block_type == QuestionBlockType.NUMERICAL:
        return OMRProcessor._detect_numerical_block(image, block, settings)
    elif block.block_type == QuestionBlockType.ALPHANUMERIC:
        return OMRProcessor._detect_alphanumeric_block(image, block, settings)
    else:
        logger.error(f"Unknown block type: {block.block_type}")
        return []
```

### 5.2 Individual Block Detectors

Each detector follows this pattern:

```python
@staticmethod
def _detect_x_matrix_block(
    image: np.ndarray,
    block: QuestionBlock,
    settings: ExamSettings
) -> List[StudentAnswer]:
    """
    Detect X-MATRIX (matrix matching) block

    Steps:
    1. Extract ROI for this block
    2. Preprocess (gray, threshold, blur)
    3. Find contours (bubbles)
    4. Group bubbles into matrix grid
    5. For each row, detect filled column
    6. Build answer structure
    7. Return StudentAnswer objects
    """
    # Implementation details in Section 6
    pass
```

---

## 6. Implementation Details

### 6.1 X-MATRIX Detection

**Algorithm:**
```python
def _detect_x_matrix_block(image, block, settings):
    # 1. Extract ROI
    roi = extract_roi(image, block.x, block.y, block.width, block.height)

    # 2. Get configuration
    num_rows = block.config.get('num_rows', 4)  # A, B, C, D
    num_options = block.config.get('num_options', 4)  # P, Q, R, S
    scoring_mode = block.config.get('scoring_mode', 'each')

    # 3. Preprocess
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    thresh = cv2.threshold(gray, ...)

    # 4. Find bubbles
    contours = find_bubbles(thresh)

    # 5. Group into grid (similar to roll number grid logic)
    grid = group_bubbles_into_grid(contours, num_rows, num_options)

    # 6. Detect filled bubbles
    matrix_answers = {}
    row_labels = ['A', 'B', 'C', 'D'][:num_rows]
    option_labels = ['P', 'Q', 'R', 'S'][:num_options]

    for row_idx in range(num_rows):
        filled_col = detect_filled_column(grid[row_idx])
        if filled_col is not None:
            matrix_answers[row_labels[row_idx]] = option_labels[filled_col]

    # 7. Create StudentAnswer object
    answer_data = {
        'type': 'x_matrix',
        'answers': matrix_answers
    }

    student_answer = StudentAnswer(
        question_number=block.start_question,  # X-matrix is one complex question
        student_answer=json.dumps(answer_data),
        correct_answer="",  # Set later from answer key
        is_correct=False,
        marks_awarded=0.0,
        block_type=QuestionBlockType.X_MATRIX,
        answer_data=answer_data
    )

    return [student_answer]
```

### 6.2 Numerical Grid Detection

**Algorithm:**
```python
def _detect_numerical_block(image, block, settings):
    # Similar structure to roll number detection
    # Reuse extract_rollno_digits logic with custom config

    num_digits = block.config.get('num_digits', 4)

    # Use existing roll number detection (it's already a numerical grid!)
    detected_number = OMRProcessor.extract_rollno_digits(
        image,
        roi_coords=calculate_roi_from_block(block),
        num_rows=num_digits,
        num_cols=10,  # 0-9
        enable_custom_grid=False,
        row_configs=[]
    )

    answer_data = {
        'type': 'numerical',
        'value': detected_number if detected_number else 'NULL'
    }

    return [StudentAnswer(
        question_number=block.start_question,
        student_answer=detected_number if detected_number else 'NULL',
        correct_answer="",
        is_correct=False,
        marks_awarded=0.0,
        block_type=QuestionBlockType.NUMERICAL,
        answer_data=answer_data
    )]
```

---

## 7. UI Integration Plan

### 7.1 Enhanced OMR Designer

**File:** `enhanced_omr_designer.py`

**Add new tab: "Question Blocks"**

UI Components:
```
┌─────────────────────────────────────┐
│ Question Blocks Configuration       │
├─────────────────────────────────────┤
│ ☐ Enable Advanced Question Types   │
│                                     │
│ Blocks:                             │
│ ┌───────────────────────────────┐  │
│ │ # │ Type      │ Questions   │...│
│ │ 1 │ GENERAL   │ Q1-40       │...│
│ │ 2 │ X-MATRIX  │ Q41         │...│
│ │ 3 │ NUMERICAL │ Q42-45      │...│
│ └───────────────────────────────┘  │
│                                     │
│ [Add Block] [Edit] [Remove]        │
│ [Auto-Layout] [Validate]           │
└─────────────────────────────────────┘
```

**Block Editor Dialog:**
```
┌────────────────────────────────────┐
│ Question Block Editor              │
├────────────────────────────────────┤
│ Block Type: [GENERAL ▼]            │
│ Questions:  [1   ] to [40  ]      │
│                                    │
│ Position & Size:                   │
│ X: [10.0] Y: [55.0] (mm)          │
│ W: [180.0] H: [200.0] (mm)        │
│                                    │
│ Type-Specific Configuration:       │
│ ┌──────────────────────────────┐  │
│ │ [Depends on selected type]   │  │
│ └──────────────────────────────┘  │
│                                    │
│ [OK] [Cancel]                      │
└────────────────────────────────────┘
```

### 7.2 Block Type Configuration Panels

**For X-MATRIX:**
```
Number of Rows (A,B,C...): [4]
Number of Options (P,Q,R...): [4]
Scoring Mode: ○ Each match  ● All or nothing
```

**For Y-MATRIX:**
```
Number of Statements: [4]
Labels: [True ] [False]
```

**For NUMERICAL:**
```
Number of Digits: [4]
☐ Allow Decimal Point
☐ Allow Negative Sign
Tolerance: [0]
```

**For ALPHANUMERIC:**
```
Number of Positions: [4]
Character Set: [ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789]
☐ Use custom set per position
```

---

## 8. Testing Strategy

### 8.1 Unit Tests

**test_question_blocks.py:**
```python
def test_x_matrix_detection():
    # Create test image with X-MATRIX bubbles
    # Detect answers
    # Verify structure

def test_numerical_detection():
    # Create test image with numerical grid
    # Detect number
    # Verify accuracy

# ... similar for each type
```

### 8.2 Integration Tests

**test_advanced_scanning.py:**
```python
def test_mixed_block_types():
    # Template with multiple block types
    # Scan test sheet
    # Verify all blocks detected correctly
```

### 8.3 UI Tests

Manual testing checklist:
- [ ] Block editor opens for each type
- [ ] Configuration saves/loads correctly
- [ ] Preview shows blocks correctly
- [ ] PDF generation includes all block types
- [ ] Scanner processes all block types

---

## 9. Implementation Timeline

### Phase 2A: Foundation (1 hour)
1. ✅ Analyze existing code
2. Create QuestionBlockType enum
3. Create QuestionBlock dataclass
4. Update ExamSettings with blocks
5. Update StudentAnswer for complex types

### Phase 2B: Core Detection (1.5 hours)
1. Implement type-aware dispatcher
2. Implement X-MATRIX detector
3. Implement Y-MATRIX detector
4. Implement NUMERICAL detector
5. Implement ALPHANUMERIC detector

### Phase 2C: UI Integration (1 hour)
1. Add "Question Blocks" tab to designer
2. Create Block Editor dialog
3. Add type-specific config panels
4. Integrate with PDF generation
5. Add validation

### Phase 2D: Testing & Polish (0.5 hour)
1. Create test images for each type
2. Run detection tests
3. Fix bugs
4. Optimize performance
5. Documentation

---

## 10. Backward Compatibility

**Strategy:**
- If `enable_advanced_blocks = False` → Use legacy `detect_answers()`
- If no blocks defined → Auto-create single GENERAL block
- Existing templates work without modification
- New templates explicitly enable advanced types

**Migration Path:**
```python
# Auto-migrate legacy settings
if not settings.question_blocks and settings.total_questions > 0:
    # Create default GENERAL block
    default_block = QuestionBlock(
        block_type=QuestionBlockType.GENERAL,
        start_question=1,
        end_question=settings.total_questions,
        config={'options_per_question': 4}
    )
    settings.question_blocks = [default_block]
```

---

## 11. Success Criteria

Phase 2 is complete when:
- [ ] All 5 question types implemented
- [ ] Detection accuracy >95% for each type
- [ ] UI supports all block types
- [ ] Existing templates still work
- [ ] Documentation complete
- [ ] All tests pass
- [ ] Performance impact <10%

---

## 12. Next Steps After Phase 2

**Phase 3: Quality Validation**
- Index points validation
- Image quality checks
- Error detection system
- Visual highlighting

**Phase 4: Candidate Database**
- Excel import
- Candidate management
- Group filtering

---

**End of Phase 2 In-Depth Plan**
