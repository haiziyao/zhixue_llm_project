import psycopg2
from psycopg2.extras import RealDictCursor
import json
from typing import Dict, Any, List, Optional

DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 5432,
    "user": "gaussdb",
    "password": "your_password",
    "database": "study_assistant",
}

def get_conn():
    return psycopg2.connect(
        host=DB_CONFIG["host"],
        port=DB_CONFIG["port"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        database=DB_CONFIG["database"],
    )

def insert_student_if_not_exists(student_id: str, name: str):
    """如果学生不存在则插入"""
    conn = get_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO students (student_id, name)
                    VALUES (%s, %s)
                    ON CONFLICT (student_id) 
                    DO UPDATE SET name = EXCLUDED.name;
                    """,
                    (student_id, name),
                )
    finally:
        conn.close()


def insert_note(
    student_id: str,
    student_name: str,
    course: str,
    raw_text: str,
    cleaned_text: str,
    analysis: Dict[str, Any],
):
    """
    analysis 结构示例：
    {
        "knowledge_points": [...],
        "scores": {"知识点A": 80, ...},
        "summary": "一句话总结"
    }
    """
    insert_student_if_not_exists(student_id, student_name)

    knowledge_points = analysis.get("knowledge_points", [])
    scores = analysis.get("scores", {})
    summary = analysis.get("summary", "")

    mastery_score = None
    if scores:
        mastery_score = sum(scores.values()) / len(scores)

    conn = get_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO notes (
                        student_id, course,
                        raw_text, cleaned_text,
                        knowledge_points_json,
                        per_point_score_json,
                        summary, mastery_score
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        student_id,
                        course,
                        raw_text,
                        cleaned_text,
                        json.dumps(knowledge_points, ensure_ascii=False),
                        json.dumps(scores, ensure_ascii=False),
                        summary,
                        mastery_score,
                    ),
                )
    finally:
        conn.close()


def get_student_notes(student_id: str, course: Optional[str] = None) -> List[Dict[str, Any]]:
    conn = get_conn()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            if course:
                cur.execute(
                    """
                    SELECT * FROM notes
                    WHERE student_id = %s AND course = %s
                    ORDER BY upload_time DESC
                    """,
                    (student_id, course),
                )
            else:
                cur.execute(
                    """
                    SELECT * FROM notes
                    WHERE student_id = %s
                    ORDER BY upload_time DESC
                    """,
                    (student_id,),
                )
            rows = cur.fetchall()
            return [dict(r) for r in rows]
    finally:
        conn.close()


def get_class_notes(course: str) -> List[Dict[str, Any]]:
    conn = get_conn()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT n.*, s.name AS student_name
                FROM notes n
                LEFT JOIN students s ON n.student_id = s.student_id
                WHERE n.course = %s
                ORDER BY n.upload_time DESC
                """,
                (course,),
            )
            rows = cur.fetchall()
            return [dict(r) for r in rows]
    finally:
        conn.close()
