#!/usr/bin/env python3
"""Simple Attendance System with admin review."""

import sqlite3
from datetime import datetime
from getpass import getpass

DB_NAME = "attendance.db"
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"


def get_connection():
    return sqlite3.connect(DB_NAME)


def initialize_database():
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL
            )
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT NOT NULL,
                date TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('Present', 'Absent')),
                marked_at TEXT NOT NULL,
                FOREIGN KEY(student_id) REFERENCES students(student_id)
            )
            """
        )
        conn.commit()


def register_student():
    sid = input("Enter student ID: ").strip()
    name = input("Enter student name: ").strip()

    if not sid or not name:
        print("Student ID and name are required.")
        return

    with get_connection() as conn:
        try:
            conn.execute("INSERT INTO students(student_id, name) VALUES (?, ?)", (sid, name))
            conn.commit()
            print("Student registered successfully.")
        except sqlite3.IntegrityError:
            print("Student ID already exists.")


def mark_attendance():
    sid = input("Enter student ID: ").strip()
    date = input("Enter date (YYYY-MM-DD, blank for today): ").strip() or datetime.now().strftime("%Y-%m-%d")
    status = input("Enter status (Present/Absent): ").strip().title()

    if status not in {"Present", "Absent"}:
        print("Invalid status.")
        return

    with get_connection() as conn:
        student = conn.execute("SELECT 1 FROM students WHERE student_id = ?", (sid,)).fetchone()
        if not student:
            print("Student not found. Register student first.")
            return

        existing = conn.execute(
            "SELECT id FROM attendance WHERE student_id = ? AND date = ?",
            (sid, date),
        ).fetchone()

        marked_at = datetime.now().isoformat(timespec="seconds")
        if existing:
            conn.execute(
                "UPDATE attendance SET status = ?, marked_at = ? WHERE id = ?",
                (status, marked_at, existing[0]),
            )
            print("Attendance updated.")
        else:
            conn.execute(
                "INSERT INTO attendance(student_id, date, status, marked_at) VALUES (?, ?, ?, ?)",
                (sid, date, status, marked_at),
            )
            print("Attendance marked.")
        conn.commit()


def admin_login():
    username = input("Admin username: ").strip()
    password = getpass("Admin password: ").strip()
    return username == ADMIN_USERNAME and password == ADMIN_PASSWORD


def admin_check_attendance():
    if not admin_login():
        print("Invalid admin credentials.")
        return

    print("\nAdmin access granted.")
    print("1. View all attendance")
    print("2. View attendance by date")
    print("3. View attendance by student")

    choice = input("Choose option: ").strip()

    query = (
        "SELECT a.date, s.student_id, s.name, a.status, a.marked_at "
        "FROM attendance a JOIN students s ON a.student_id = s.student_id "
    )
    params = ()

    if choice == "2":
        date = input("Enter date (YYYY-MM-DD): ").strip()
        query += "WHERE a.date = ? "
        params = (date,)
    elif choice == "3":
        sid = input("Enter student ID: ").strip()
        query += "WHERE s.student_id = ? "
        params = (sid,)

    query += "ORDER BY a.date DESC, s.student_id"

    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()

    if not rows:
        print("No attendance records found.")
        return

    print("\nDate       | Student ID | Name                 | Status  | Marked At")
    print("-" * 78)
    for date, sid, name, status, marked_at in rows:
        print(f"{date:<10} | {sid:<10} | {name:<20} | {status:<7} | {marked_at}")


def main_menu():
    initialize_database()

    while True:
        print("\n=== Attendance System ===")
        print("1. Register student")
        print("2. Mark attendance")
        print("3. Admin check attendance")
        print("4. Exit")

        choice = input("Choose option: ").strip()

        if choice == "1":
            register_student()
        elif choice == "2":
            mark_attendance()
        elif choice == "3":
            admin_check_attendance()
        elif choice == "4":
            print("Goodbye!")
            break
        else:
            print("Invalid option.")


if __name__ == "__main__":
    main_menu()
