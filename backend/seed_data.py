"""
Seed the local MongoDB with SEVEN demo employees, each with their own task list,
leave balances, designation, etc.

Run with:
    python seed_data.py

Login credentials (all use the same password):
    EMP1001 / password123   - Aarav Iyer          - Software Engineer II
    EMP1002 / password123   - Priya Nair          - Software Engineer
    EMP1003 / password123   - Rohan Mehta         - Tech Lead
    EMP1004 / password123   - Ananya Reddy        - QA Engineer
    EMP1005 / password123   - Vikram Joshi        - DevOps Engineer
    EMP1006 / password123   - Sneha Kapoor        - Product Manager
    EMP1007 / password123   - Karthik Subramanian - Senior Data Scientist
"""

import os
import sys
import django

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")
django.setup()

import bcrypt
from apps.employees.models import Employee, Task


EMPLOYEES = [
    {
        "emp_id": "EMP1001",
        "name": "Aarav Iyer",
        "email": "aarav.iyer@example.com",
        "department": "Engineering",
        "designation": "Software Engineer II",
        "manager_id": "EMP1003",
        "leave_balance": {
            "casual": 12, "sick": 12, "earned": 18,
            "advance_earned": 5, "adoption": 90, "lwp": 0,
            "flexi": 2,
        },
        "ctc_band": 14,  # used by seed_documents to vary slip amounts
        "tasks": [
            ("T-1001", "Implement attendance API",      "HR Portal",       True,  24),
            ("T-1002", "Code review for leave module",  "HR Portal",       True,  8),
            ("T-1003", "Mongo index investigation",     "Platform",        True,  6),
            ("U-1001", "Internal hackathon prep",       "Innovation",      False, 10),
        ],
    },
    {
        "emp_id": "EMP1002",
        "name": "Priya Nair",
        "email": "priya.nair@example.com",
        "department": "Engineering",
        "designation": "Software Engineer",
        "manager_id": "EMP1003",
        "leave_balance": {
            "casual": 10, "sick": 12, "earned": 14,
            "advance_earned": 5, "adoption": 90, "lwp": 0,
            "flexi": 2,
        },
        "ctc_band": 10,
        "tasks": [
            ("T-2001", "Frontend dashboard fixes",      "HR Portal",       True,  20),
            ("T-2002", "Write unit tests for leave",    "HR Portal",       True,  10),
            ("U-2001", "Documentation cleanup",         "General",         False, 4),
        ],
    },
    {
        "emp_id": "EMP1003",
        "name": "Rohan Mehta",
        "email": "rohan.mehta@example.com",
        "department": "Engineering",
        "designation": "Tech Lead",
        "manager_id": "EMP1006",
        "leave_balance": {
            "casual": 12, "sick": 12, "earned": 22,
            "advance_earned": 5, "adoption": 90, "lwp": 0,
            "flexi": 2,
        },
        "ctc_band": 22,
        "tasks": [
            ("T-3001", "Architecture review for HR portal", "HR Portal",  True, 16),
            ("T-3002", "Mentor new joiners",                "Operations", True, 8),
            ("U-3001", "Tech radar update",                 "Innovation", False, 6),
        ],
    },
    {
        "emp_id": "EMP1004",
        "name": "Ananya Reddy",
        "email": "ananya.reddy@example.com",
        "department": "Quality Assurance",
        "designation": "QA Engineer",
        "manager_id": "EMP1003",
        "leave_balance": {
            "casual": 12, "sick": 10, "earned": 16,
            "advance_earned": 5, "adoption": 90, "lwp": 0,
            "flexi": 2,
        },
        "ctc_band": 8,
        "tasks": [
            ("T-4001", "Write E2E regression suite", "HR Portal", True, 24),
            ("T-4002", "Run load test scenarios",    "Platform",  True, 12),
        ],
    },
    {
        "emp_id": "EMP1005",
        "name": "Vikram Joshi",
        "email": "vikram.joshi@example.com",
        "department": "DevOps",
        "designation": "DevOps Engineer",
        "manager_id": "EMP1003",
        "leave_balance": {
            "casual": 12, "sick": 12, "earned": 18,
            "advance_earned": 5, "adoption": 90, "lwp": 0,
            "flexi": 2,
        },
        "ctc_band": 15,
        "tasks": [
            ("T-5001", "Set up CI/CD for HR portal", "Platform", True,  20),
            ("T-5002", "Investigate prod outage",    "Platform", True,  8),
            ("U-5001", "Cost optimization study",    "Platform", False, 12),
        ],
    },
    {
        "emp_id": "EMP1006",
        "name": "Sneha Kapoor",
        "email": "sneha.kapoor@example.com",
        "department": "Product",
        "designation": "Product Manager",
        "manager_id": None,
        "leave_balance": {
            "casual": 12, "sick": 12, "earned": 24,
            "advance_earned": 5, "adoption": 90, "lwp": 0,
            "flexi": 2,
        },
        "ctc_band": 25,
        "tasks": [
            ("T-6001", "Q2 roadmap planning",        "Strategy",     True, 16),
            ("T-6002", "Stakeholder review meetings","Strategy",     True, 12),
            ("U-6001", "Competitor analysis",        "Research",     False, 8),
        ],
    },
    {
        "emp_id": "EMP1007",
        "name": "Karthik Subramanian",
        "email": "karthik.subramanian@example.com",
        "department": "Data Science",
        "designation": "Senior Data Scientist",
        "manager_id": "EMP1006",
        "leave_balance": {
            "casual": 12, "sick": 12, "earned": 20,
            "advance_earned": 5, "adoption": 90, "lwp": 0,
            "flexi": 2,
        },
        "ctc_band": 22,
        "tasks": [
            ("T-7001", "Recommendation engine v2",   "ML Platform",  True,  28),
            ("T-7002", "A/B test analysis",          "Analytics",    True,  10),
            ("U-7001", "Research paper review",      "Research",     False, 6),
        ],
    },
]


def _make_pw():
    return bcrypt.hashpw(b"password123", bcrypt.gensalt()).decode()


def main():
    created, updated = 0, 0
    for spec in EMPLOYEES:
        existing = Employee.objects(emp_id=spec["emp_id"]).first()
        tasks = [
            Task(task_id=t[0], title=t[1], project=t[2], is_assigned=t[3], estimated_hours=t[4])
            for t in spec["tasks"]
        ]
        if existing:
            existing.name = spec["name"]
            existing.email = spec["email"]
            existing.department = spec["department"]
            existing.designation = spec["designation"]
            existing.manager_id = spec.get("manager_id")
            existing.leave_balance = spec["leave_balance"]
            existing.tasks = tasks
            existing.save()
            updated += 1
            print(f"  updated {spec['emp_id']}  ({spec['name']})")
        else:
            emp = Employee(
                emp_id     = spec["emp_id"],
                name       = spec["name"],
                email      = spec["email"],
                password   = _make_pw(),
                department = spec["department"],
                designation= spec["designation"],
                manager_id = spec.get("manager_id"),
                leave_balance = spec["leave_balance"],
                tasks      = tasks,
            )
            emp.save()
            created += 1
            print(f"  created {spec['emp_id']}  ({spec['name']})")

    print(f"\nDone. Created {created}, updated {updated}. All passwords: password123")


if __name__ == "__main__":
    main()
