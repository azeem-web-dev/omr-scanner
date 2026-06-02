"""
Subject Master System for OMR Scanner
Handles subject definitions, topics/tags, and question allocation
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
import json
from pathlib import Path


@dataclass
class Topic:
    """Represents a topic/tag within a subject"""
    name: str
    tag: str  # Short identifier (e.g., "MECH" for Mechanics)

    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'tag': self.tag
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Topic':
        return cls(name=data['name'], tag=data['tag'])


@dataclass
class Subject:
    """Represents a subject with its topics"""
    name: str
    topics: List[Topic] = field(default_factory=list)
    color: str = "#3498db"  # Default blue color for visual distinction
    code: str = ""  # Subject code (e.g., "PHY" for Physics)

    def add_topic(self, topic: Topic):
        """Add a topic to the subject"""
        self.topics.append(topic)

    def remove_topic(self, topic_tag: str):
        """Remove a topic by its tag"""
        self.topics = [t for t in self.topics if t.tag != topic_tag]

    def get_topic(self, tag: str) -> Optional[Topic]:
        """Get a topic by its tag"""
        for topic in self.topics:
            if topic.tag == tag:
                return topic
        return None

    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'code': self.code,
            'color': self.color,
            'topics': [t.to_dict() for t in self.topics]
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Subject':
        subject = cls(
            name=data['name'],
            color=data.get('color', '#3498db'),
            code=data.get('code', '')
        )
        subject.topics = [Topic.from_dict(t) for t in data.get('topics', [])]
        return subject


@dataclass
class SubjectAllocation:
    """Represents how questions are allocated to subjects"""
    subject: str  # Subject name
    subject_code: str  # Subject code
    start_question: int
    end_question: int
    cutoff: float = 0.0  # Minimum passing marks for this subject
    max_marks: float = 0.0  # Maximum marks for this subject
    topic_mapping: Dict[int, str] = field(default_factory=dict)  # Question number -> Topic tag

    @property
    def num_questions(self) -> int:
        """Number of questions in this allocation"""
        return self.end_question - self.start_question + 1

    def is_question_in_range(self, question_num: int) -> bool:
        """Check if a question number is within this allocation"""
        return self.start_question <= question_num <= self.end_question

    def assign_topic_to_question(self, question_num: int, topic_tag: str):
        """Assign a topic to a specific question"""
        if self.is_question_in_range(question_num):
            self.topic_mapping[question_num] = topic_tag

    def get_topic_for_question(self, question_num: int) -> Optional[str]:
        """Get the topic tag for a specific question"""
        return self.topic_mapping.get(question_num)

    def to_dict(self) -> Dict[str, Any]:
        return {
            'subject': self.subject,
            'subject_code': self.subject_code,
            'start_question': self.start_question,
            'end_question': self.end_question,
            'cutoff': self.cutoff,
            'max_marks': self.max_marks,
            'topic_mapping': {str(k): v for k, v in self.topic_mapping.items()}
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SubjectAllocation':
        allocation = cls(
            subject=data['subject'],
            subject_code=data.get('subject_code', ''),
            start_question=data['start_question'],
            end_question=data['end_question'],
            cutoff=data.get('cutoff', 0.0),
            max_marks=data.get('max_marks', 0.0)
        )
        # Convert string keys back to integers
        allocation.topic_mapping = {int(k): v for k, v in data.get('topic_mapping', {}).items()}
        return allocation


class SubjectMaster:
    """Manages the master list of subjects and their definitions"""

    def __init__(self):
        self.subjects: Dict[str, Subject] = {}
        self._load_predefined_subjects()

    def _load_predefined_subjects(self):
        """Load predefined subjects with common topics"""

        # Physics
        physics = Subject("Physics", code="PHY", color="#e74c3c")
        physics.topics = [
            Topic("Mechanics", "MECH"),
            Topic("Thermodynamics", "THERMO"),
            Topic("Optics", "OPT"),
            Topic("Electricity", "ELEC"),
            Topic("Magnetism", "MAG"),
            Topic("Modern Physics", "MODERN"),
            Topic("Waves", "WAVE")
        ]
        self.subjects["Physics"] = physics

        # Chemistry
        chemistry = Subject("Chemistry", code="CHEM", color="#9b59b6")
        chemistry.topics = [
            Topic("Organic Chemistry", "ORG"),
            Topic("Inorganic Chemistry", "INORG"),
            Topic("Physical Chemistry", "PHYS"),
            Topic("Analytical Chemistry", "ANAL"),
            Topic("Biochemistry", "BIO")
        ]
        self.subjects["Chemistry"] = chemistry

        # Mathematics
        mathematics = Subject("Mathematics", code="MATH", color="#3498db")
        mathematics.topics = [
            Topic("Algebra", "ALG"),
            Topic("Calculus", "CALC"),
            Topic("Trigonometry", "TRIG"),
            Topic("Geometry", "GEO"),
            Topic("Statistics", "STAT"),
            Topic("Probability", "PROB"),
            Topic("Vectors", "VEC"),
            Topic("Matrices", "MAT")
        ]
        self.subjects["Mathematics"] = mathematics

        # Biology
        biology = Subject("Biology", code="BIO", color="#27ae60")
        biology.topics = [
            Topic("Botany", "BOT"),
            Topic("Zoology", "ZOO"),
            Topic("Genetics", "GEN"),
            Topic("Ecology", "ECO"),
            Topic("Human Physiology", "PHYS"),
            Topic("Cell Biology", "CELL")
        ]
        self.subjects["Biology"] = biology

        # English
        english = Subject("English", code="ENG", color="#f39c12")
        english.topics = [
            Topic("Grammar", "GRAM"),
            Topic("Vocabulary", "VOCAB"),
            Topic("Comprehension", "COMP"),
            Topic("Writing", "WRITE"),
            Topic("Literature", "LIT")
        ]
        self.subjects["English"] = english

        # Computer Science
        cs = Subject("Computer Science", code="CS", color="#34495e")
        cs.topics = [
            Topic("Programming", "PROG"),
            Topic("Data Structures", "DS"),
            Topic("Algorithms", "ALGO"),
            Topic("Databases", "DB"),
            Topic("Networks", "NET"),
            Topic("Operating Systems", "OS")
        ]
        self.subjects["Computer Science"] = cs

        # General Knowledge
        gk = Subject("General Knowledge", code="GK", color="#95a5a6")
        gk.topics = [
            Topic("Current Affairs", "CA"),
            Topic("History", "HIST"),
            Topic("Geography", "GEO"),
            Topic("Science", "SCI"),
            Topic("Sports", "SPORT")
        ]
        self.subjects["General Knowledge"] = gk

        # Reasoning
        reasoning = Subject("Reasoning", code="REAS", color="#16a085")
        reasoning.topics = [
            Topic("Logical Reasoning", "LOG"),
            Topic("Verbal Reasoning", "VERB"),
            Topic("Non-Verbal Reasoning", "NONVERB"),
            Topic("Analytical Reasoning", "ANAL")
        ]
        self.subjects["Reasoning"] = reasoning

    def add_subject(self, subject: Subject):
        """Add a custom subject"""
        self.subjects[subject.name] = subject

    def remove_subject(self, subject_name: str):
        """Remove a subject"""
        if subject_name in self.subjects:
            del self.subjects[subject_name]

    def get_subject(self, name: str) -> Optional[Subject]:
        """Get a subject by name"""
        return self.subjects.get(name)

    def get_all_subjects(self) -> List[Subject]:
        """Get list of all subjects"""
        return list(self.subjects.values())

    def get_subject_names(self) -> List[str]:
        """Get list of all subject names"""
        return list(self.subjects.keys())

    def save_to_file(self, filepath: Path):
        """Save subjects to JSON file"""
        data = {
            'subjects': [s.to_dict() for s in self.subjects.values()]
        }
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def load_from_file(self, filepath: Path):
        """Load subjects from JSON file"""
        if not filepath.exists():
            return

        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        self.subjects = {}
        for subject_data in data.get('subjects', []):
            subject = Subject.from_dict(subject_data)
            self.subjects[subject.name] = subject

    def to_dict(self) -> Dict[str, Any]:
        """Export to dictionary"""
        return {
            'subjects': [s.to_dict() for s in self.subjects.values()]
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SubjectMaster':
        """Import from dictionary"""
        master = cls()
        master.subjects = {}
        for subject_data in data.get('subjects', []):
            subject = Subject.from_dict(subject_data)
            master.subjects[subject.name] = subject
        return master


class TestSubjectConfiguration:
    """Configuration for subjects in a specific test"""

    def __init__(self, test_name: str = ""):
        self.test_name = test_name
        self.allocations: List[SubjectAllocation] = []

    def add_allocation(self, allocation: SubjectAllocation):
        """Add a subject allocation"""
        self.allocations.append(allocation)

    def remove_allocation(self, subject_name: str):
        """Remove allocation by subject name"""
        self.allocations = [a for a in self.allocations if a.subject != subject_name]

    def get_allocation_for_question(self, question_num: int) -> Optional[SubjectAllocation]:
        """Get the subject allocation for a specific question"""
        for allocation in self.allocations:
            if allocation.is_question_in_range(question_num):
                return allocation
        return None

    def get_subject_for_question(self, question_num: int) -> Optional[str]:
        """Get the subject name for a specific question"""
        allocation = self.get_allocation_for_question(question_num)
        return allocation.subject if allocation else None

    def get_topic_for_question(self, question_num: int) -> Optional[str]:
        """Get the topic tag for a specific question"""
        allocation = self.get_allocation_for_question(question_num)
        if allocation:
            return allocation.get_topic_for_question(question_num)
        return None

    def validate_allocations(self, total_questions: int) -> List[str]:
        """Validate that allocations cover all questions without gaps or overlaps"""
        errors = []

        # Sort allocations by start question
        sorted_allocs = sorted(self.allocations, key=lambda a: a.start_question)

        # Check for gaps and overlaps
        expected_next = 1
        for allocation in sorted_allocs:
            if allocation.start_question < expected_next:
                errors.append(f"Overlap detected: {allocation.subject} starts at Q{allocation.start_question} but Q{expected_next} was expected")
            elif allocation.start_question > expected_next:
                errors.append(f"Gap detected: Questions {expected_next} to {allocation.start_question - 1} are not allocated")

            if allocation.end_question < allocation.start_question:
                errors.append(f"Invalid range: {allocation.subject} end question {allocation.end_question} < start question {allocation.start_question}")

            expected_next = allocation.end_question + 1

        # Check if all questions are covered
        if sorted_allocs and sorted_allocs[-1].end_question < total_questions:
            errors.append(f"Incomplete allocation: Questions {sorted_allocs[-1].end_question + 1} to {total_questions} are not allocated")

        return errors

    def get_subject_summary(self) -> List[Dict[str, Any]]:
        """Get summary of all subject allocations"""
        summary = []
        for allocation in self.allocations:
            summary.append({
                'subject': allocation.subject,
                'code': allocation.subject_code,
                'questions': f"{allocation.start_question}-{allocation.end_question}",
                'count': allocation.num_questions,
                'cutoff': allocation.cutoff,
                'max_marks': allocation.max_marks
            })
        return summary

    def to_dict(self) -> Dict[str, Any]:
        """Export to dictionary"""
        return {
            'test_name': self.test_name,
            'allocations': [a.to_dict() for a in self.allocations]
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'TestSubjectConfiguration':
        """Import from dictionary"""
        config = cls(test_name=data.get('test_name', ''))
        config.allocations = [SubjectAllocation.from_dict(a) for a in data.get('allocations', [])]
        return config

    def save_to_file(self, filepath: Path):
        """Save configuration to JSON file"""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)

    @classmethod
    def load_from_file(cls, filepath: Path) -> 'TestSubjectConfiguration':
        """Load configuration from JSON file"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return cls.from_dict(data)


# Global instance
_subject_master = None

def get_subject_master() -> SubjectMaster:
    """Get the global SubjectMaster instance"""
    global _subject_master
    if _subject_master is None:
        _subject_master = SubjectMaster()
    return _subject_master


if __name__ == "__main__":
    # Test the subject master system
    master = get_subject_master()

    print("Available Subjects:")
    for subject in master.get_all_subjects():
        print(f"\n{subject.name} ({subject.code}):")
        for topic in subject.topics:
            print(f"  - {topic.name} ({topic.tag})")

    # Test subject allocation
    print("\n\nTest Subject Configuration:")
    test_config = TestSubjectConfiguration("JEE Main Mock Test")

    # Allocate questions to subjects
    test_config.add_allocation(SubjectAllocation("Physics", "PHY", 1, 30, cutoff=30.0, max_marks=120))
    test_config.add_allocation(SubjectAllocation("Chemistry", "CHEM", 31, 60, cutoff=30.0, max_marks=120))
    test_config.add_allocation(SubjectAllocation("Mathematics", "MATH", 61, 90, cutoff=30.0, max_marks=120))

    # Validate
    errors = test_config.validate_allocations(90)
    if errors:
        print("Validation errors:")
        for error in errors:
            print(f"  - {error}")
    else:
        print("Validation passed!")

    # Print summary
    print("\nSubject Summary:")
    for item in test_config.get_subject_summary():
        print(f"  {item['subject']} ({item['code']}): Q{item['questions']} - {item['count']} questions, Cutoff: {item['cutoff']}")
