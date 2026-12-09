import random
from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group
from django.db import transaction
from django.utils import timezone

from employees.models import Department, Employee
from customers.models import Customer
from leads.models import Lead
from sales.models import Sale
from tasks.models import Task
from followups.models import FollowUp


class Command(BaseCommand):

    help = "Generate fictional CRM showcase data"

    @transaction.atomic
    def handle(self, *args, **kwargs):

        random.seed(42)

        # 1. Create departments

        departments = []

        for name in [
            "Sales",
            "Marketing",
            "Finance",
            "IT",
            "Customer Support"
        ]:
            department, _ = Department.objects.get_or_create(
                name=name
            )
            departments.append(department)

        # 2. Create employees

        employee_names = [
            "Aarav Sharma",
            "Priya Patil",
            "Rohan Mehta",
            "Sneha Joshi",
            "Aditya Kulkarni",
            "Neha Deshmukh",
            "Rahul Shah",
            "Ananya Rao",
            "Karan Gupta",
            "Isha Verma",
            "Vikram Jain",
            "Pooja More"
        ]

        employees = []

        role, _ = Group.objects.get_or_create(
            name="Employee"
        )

        for i, name in enumerate(employee_names, 1):

            user, created = User.objects.get_or_create(
                username=f"showcase_employee_{i}",
                defaults={"is_active": False}
            )

            if created:
                user.set_unusable_password()
                user.save()

            user.groups.add(role)

            employee, _ = Employee.objects.get_or_create(
                user=user,
                defaults={
                    "name": name,
                    "department": departments[
                        (i - 1) % len(departments)
                    ],
                    "designation": random.choice([
                        "Executive",
                        "Analyst",
                        "Manager",
                        "Coordinator"
                    ]),
                    "email": f"employee{i}@example.com",
                    "status": "Active"
                }
            )

            employees.append(employee)

        # 3. Create customers

        companies = [
            "Nova Technologies",
            "Vertex Solutions",
            "BluePeak Systems",
            "Orbit Digital",
            "Prime Ventures",
            "Nexora Industries",
            "CloudBridge Solutions",
            "BrightPath Consulting",
            "Zenith Enterprises",
            "CoreLink Services"
        ]

        customers = []

        for i in range(1, 31):

            company = companies[(i - 1) % len(companies)]

            customer, _ = Customer.objects.get_or_create(
                email=f"showcase.customer{i}@example.com",
                defaults={
                    "name": f"Demo Client {i:02d}",
                    "company": company,
                    "category": random.choice([
                        "Individual",
                        "Business",
                        "Enterprise"
                    ]),
                    "assigned_to": random.choice(employees),
                    "notes": "Fictional demonstration record"
                }
            )

            customers.append(customer)

        # 4. Create leads

        leads = []

        lead_statuses = [
            "New",
            "Contacted",
            "Qualified",
            "Proposal",
            "Negotiation",
            "Converted",
            "Lost"
        ]

        for i in range(1, 46):

            status = lead_statuses[
                (i - 1) % len(lead_statuses)
            ]

            lead, _ = Lead.objects.get_or_create(
                email=f"showcase.lead{i}@example.com",
                defaults={
                    "name": f"Demo Prospect {i:02d}",
                    "company": random.choice(companies),
                    "source": random.choice([
                        "Website",
                        "LinkedIn",
                        "Referral",
                        "Email",
                        "Social Media"
                    ]),
                    "assigned_to": random.choice(employees),
                    "priority": random.choice([
                        "Low", "Medium", "High"
                    ]),
                    "status": status,
                    "customer": (
                        random.choice(customers)
                        if status == "Converted"
                        else None
                    )
                }
            )

            leads.append(lead)

        # 5. Create monthly sales

        monthly_revenue = {
            7: 85000,
            8: 120000,
            9: 98000,
            10: 165000,
            11: 210000,
            12: 285000
        }

        for month, revenue in monthly_revenue.items():

            for i in range(1, 11):

                Sale.objects.get_or_create(
                    title=f"Showcase Sale 2026-{month:02d}-{i:02d}",
                    defaults={
                        "customer": random.choice(customers),
                        "amount": revenue // 10,
                        "date": date(
                            2026, month,
                            i if month != 12 else min(i, 9)
                        ),
                        "assigned_to": random.choice(employees),
                        "status": "Won"
                    }
                )

        # 6. Create tasks

        task_titles = [
            "Contact potential customer",
            "Prepare sales proposal",
            "Review customer feedback",
            "Update client information",
            "Prepare monthly report"
        ]

        for i in range(1, 26):

            Task.objects.get_or_create(
                title=f"Demo Task {i:02d} - "
                      f"{random.choice(task_titles)}",
                defaults={
                    "notes": "Sample business activity",
                    "deadline": timezone.now() + timedelta(
                        days=i
                    ),
                    "assigned_to": random.choice(employees),
                    "priority": random.choice([
                        "Low", "Medium", "High"
                    ]),
                    "status": random.choice([
                        "Pending",
                        "In progress",
                        "Completed"
                    ])
                }
            )

        # 7. Create follow-ups

        followup_titles = [
            "Customer feedback call",
            "Product demonstration",
            "Proposal discussion",
            "Sales follow-up",
            "Client meeting"
        ]

        for i in range(1, 21):

            FollowUp.objects.get_or_create(
                title=f"Demo Follow-up {i:02d} - "
                      f"{random.choice(followup_titles)}",
                defaults={
                    "customer": random.choice(customers),
                    "scheduled_at": timezone.now() + timedelta(
                        days=i
                    ),
                    "notes": "Fictional customer interaction",
                    "assigned_to": random.choice(employees),
                    "status": random.choice([
                        "Upcoming",
                        "Completed",
                        "Cancelled"
                    ])
                }
            )

        # 8. Display results

        self.stdout.write(
            self.style.SUCCESS(
                "CRM showcase data created successfully!"
            )
        )

        self.stdout.write(f"Customers: {Customer.objects.count()}")
        self.stdout.write(f"Employees: {Employee.objects.count()}")
        self.stdout.write(f"Departments: {Department.objects.count()}")
        self.stdout.write(f"Leads: {Lead.objects.count()}")
        self.stdout.write(f"Sales: {Sale.objects.count()}")
        self.stdout.write(f"Tasks: {Task.objects.count()}")
        self.stdout.write(f"Follow-ups: {FollowUp.objects.count()}")