import sqlite3

DB_NAME = "students.db"

def setup_db(conn):
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS student (
            student_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            age INTEGER NOT NULL CHECK (age >= 0)
        );
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS registered_courses (
            student_id INTEGER NOT NULL,
            course_id TEXT NOT NULL,
            PRIMARY KEY (student_id, course_id),
            FOREIGN KEY (student_id) REFERENCES student(student_id) ON DELETE CASCADE
        );
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS grades (
            student_id INTEGER NOT NULL,
            course_id TEXT NOT NULL,
            grade REAL NOT NULL CHECK (grade >= 0),
            PRIMARY KEY (student_id, course_id),
            FOREIGN KEY (student_id) REFERENCES student(student_id) ON DELETE CASCADE
        );
    """)
    conn.commit()

def seed_sample_data(conn):
    conn.execute("DELETE FROM grades;")
    conn.execute("DELETE FROM registered_courses;")
    conn.execute("DELETE FROM student;")

    conn.executemany(
        "INSERT INTO student(student_id, name, age) VALUES (?, ?, ?);",
        [(1, "Ali", 19), (2, "Maya", 20), (3, "Sara", 18)]
    )

    conn.executemany(
        "INSERT INTO registered_courses(student_id, course_id) VALUES (?, ?);",
        [(1, "EECE311"), (1, "EECE340"), (2, "EECE311"), (2, "MATH201"), (3, "MATH201")]
    )

    conn.executemany(
        "INSERT INTO grades(student_id, course_id, grade) VALUES (?, ?, ?);",
        [(1, "EECE311", 78), (1, "EECE340", 92), (2, "EECE311", 85), (2, "MATH201", 74), (3, "MATH201", 95)]
    )

    conn.commit()

def get_max_grade_with_course(conn, student_id):
    return conn.execute("""
        SELECT g.student_id, g.course_id, g.grade
        FROM grades g
        WHERE g.student_id = ?
          AND g.grade = (SELECT MAX(grade) FROM grades WHERE student_id = ?);
    """, (student_id, student_id)).fetchall()

def get_average_grade(conn, student_id):
    return conn.execute("""
        SELECT student_id, AVG(grade) AS avg_grade
        FROM grades
        WHERE student_id = ?
        GROUP BY student_id;
    """, (student_id,)).fetchone()

def main():
    with sqlite3.connect(DB_NAME) as conn:
        setup_db(conn)
        seed_sample_data(conn)

        student_id = 1

        max_rows = get_max_grade_with_course(conn, student_id)
        if not max_rows:
            print("No grades found.")
        else:
            for sid, course, grade in max_rows:
                print(sid, course, grade)

        avg_row = get_average_grade(conn, student_id)
        if not avg_row:
            print("No grades found.")
        else:
            sid, avg_grade = avg_row
            print(sid, round(avg_grade, 2))

if __name__ == "__main__":
    main()