-- openGauss init script
CREATE DATABASE study_assistant WITH ENCODING 'UTF8' TEMPLATE template0;
\c study_assistant;
CREATE TABLE IF NOT EXISTS students (
    id SERIAL PRIMARY KEY,
    student_id VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(50) NOT NULL
);
CREATE TABLE IF NOT EXISTS notes (
    id SERIAL PRIMARY KEY,
    student_id VARCHAR(20) NOT NULL,
    course VARCHAR(50) NOT NULL,
    raw_text TEXT,
    cleaned_text TEXT,
    knowledge_points_json TEXT,
    per_point_score_json TEXT,
    summary TEXT,
    mastery_score FLOAT,
    upload_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);