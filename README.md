# Attendance System with Admin Check

A simple command-line attendance system built with Python and SQLite.

## Features

- Register students
- Mark attendance (Present/Absent)
- Admin login to check attendance
  - View all records
  - Filter by date
  - Filter by student

## Default Admin Credentials

- Username: `admin`
- Password: `admin123`

## Run

```bash
python3 attendance_system.py
```

## Notes

- Attendance is stored in `attendance.db` (auto-created).
- Marking attendance for the same student and date updates the existing record.
