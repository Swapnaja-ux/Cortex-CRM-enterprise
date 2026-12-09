from datetime import datetime, timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from customers.models import Customer
from employees.models import Employee
from leads.models import Lead
from sales.models import Sale
from tasks.models import Task
from followups.models import FollowUp
from dashboard.models import Activity


class Command(BaseCommand):

    help = "Improve fictional CRM showcase records"

    @transaction.atomic
    def handle(self, *args, **kwargs):

        # 1. Improve customer names

        customer_names = [
            "Siddharth Kulkarni",
            "Anjali Deshmukh",
            "Arjun Mehta",
            "Riya Malhotra",
            "Vishal Patil",
            "Kavya Sharma",
            "Akash Joshi",
            "Tanvi Shah",
            "Omkar Jadhav",
            "Ishita Gupta",
            "Saurabh Pawar",
            "Meera Rao",
            "Nikhil Verma",
            "Aditi More",
            "Pranav Jain",
            "Sakshi Shinde",
            "Yash Bhosale",
            "Shruti Naik",
            "Atharva Kale",
            "Rutuja Chavan",
            "Harsh Agarwal",
            "Pallavi Mishra",
            "Kunal Sane",
            "Vaishnavi Patil",
            "Dev Kapoor",
            "Anushka Singh",
            "Rohit Gaikwad",
            "Mansi Joshi",
            "Abhishek Shah",
            "Shreya Kulkarni"
        ]

        for i, name in enumerate(customer_names, 1):

            email = f"showcase.customer{i}@example.com"

            Customer.objects.filter(email=email).update(
                name=name
            )

        Customer.objects.filter(
            email="customer@example.com",
            name="Sample customer"
        ).update(
            name="Rajesh Desai",
            company="SilverLine Technologies"
        )

        # 2. Improve customer registration dates

        monthly_customers = {
            7: 2,
            8: 3,
            9: 4,
            10: 5,
            11: 7,
            12: 9
        }

        customer_number = 1

        for month, count in monthly_customers.items():

            for day in range(1, count + 1):

                created_date = timezone.make_aware(
                    datetime(2026, month, day, 10, 30)
                )

                Customer.objects.filter(
                    email=(
                        f"showcase.customer"
                        f"{customer_number}@example.com"
                    )
                ).update(
                    created_at=created_date
                )

                customer_number += 1

        # 3. Improve employee names

        Employee.objects.filter(
            user__username="demo-sales",
            name="Demo employee"
        ).update(
            name="Rohan Sharma",
            designation="Sales Executive"
        )

        # 4. Improve lead names

        first_names = [
            "Aarav", "Diya", "Vihaan",
            "Myra", "Kabir", "Avni",
            "Reyansh", "Saanvi", "Ishaan"
        ]

        last_names = [
            "Sharma",
            "Patil",
            "Mehta",
            "Joshi",
            "Deshmukh"
        ]

        lead_names = [
            f"{first} {last}"
            for last in last_names
            for first in first_names
        ]

        for i, name in enumerate(lead_names, 1):

            Lead.objects.filter(
                email=f"showcase.lead{i}@example.com"
            ).update(
                name=name
            )

        Lead.objects.filter(
            email="lead@example.com",
            name="Sample lead"
        ).update(
            name="Kartik Verma",
            company="Summit Digital Solutions"
        )

        # 5. Improve sales titles

        products = [
            "Enterprise Software Subscription",
            "Cloud Hosting Package",
            "CRM Implementation",
            "Business Analytics Solution",
            "Technical Support Contract",
            "Database Management Solution",
            "Digital Marketing Package",
            "Cybersecurity Assessment",
            "IT Consulting Services",
            "Annual Maintenance Contract"
        ]

        for month in range(7, 13):

            for i, product in enumerate(products, 1):

                old_title = (
                    f"Showcase Sale 2026-{month:02d}-{i:02d}"
                )

                new_title = (
                    f"{product} - 2026-{month:02d}"
                )

                Sale.objects.filter(
                    title=old_title
                ).update(
                    title=new_title
                )

        Sale.objects.filter(
            title="Sample sale",
            customer__email="customer@example.com"
        ).update(
            title="Business Software License"
        )

        # 6. Improve task titles

        for i in range(1, 26):

            tasks = Task.objects.filter(
                title__startswith=f"Demo Task {i:02d} - "
            )

            for task in tasks:

                activity = task.title.split(" - ", 1)[1]

                employee = (
                    task.assigned_to.name
                    if task.assigned_to
                    else "Sales Team"
                )

                task.title = f"{activity} - {employee}"

                task.save(update_fields=["title"])

        Task.objects.filter(
            title="Sample task",
            assigned_to__user__username="demo-sales"
        ).update(
            title="Review monthly sales performance"
        )

        # 7. Improve follow-up titles

        for i in range(1, 21):

            followups = FollowUp.objects.filter(
                title__startswith=f"Demo Follow-up {i:02d} - "
            )

            for followup in followups:

                activity = followup.title.split(" - ", 1)[1]

                customer = (
                    followup.customer.name
                    if followup.customer
                    else "Client"
                )

                followup.title = f"{activity} - {customer}"

                followup.save(update_fields=["title"])

        # 8. Create fictional recent activities

        activities = [
            "New customer registered: Shreya Kulkarni",
            "Enterprise software proposal prepared",
            "Sales agreement completed",
            "Customer feedback reviewed",
            "Monthly revenue report generated",
            "Product demonstration scheduled",
            "New business lead qualified",
            "Customer meeting successfully completed"
        ]

        for i, description in enumerate(activities):

            activity, created = Activity.objects.get_or_create(
                description=f"[Demo] {description}",
                user=None
            )

            if created:

                Activity.objects.filter(
                    pk=activity.pk
                ).update(
                    created_at=(
                        timezone.now() - timedelta(hours=8-i)
                    )
                )

        # 9. Display results

        self.stdout.write(
            self.style.SUCCESS(
                "CRM showcase data improved successfully!"
            )
        )

        self.stdout.write(
            "Customer and lead names updated."
        )

        self.stdout.write(
            "Customer registration dates updated."
        )

        self.stdout.write(
            "Sales, tasks and follow-up titles updated."
        )

        self.stdout.write(
            "Recent demo activities added."
        )