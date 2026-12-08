from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group,User
from employees.models import Department,Employee
from customers.models import Customer
from leads.models import Lead
from sales.models import Sale
from tasks.models import Task
from django.utils import timezone
class Command(BaseCommand):
    help='Create role groups and sample CRM records (no demo login password).'
    def handle(self,*args,**kwargs):
        for role in ['Admin','Manager','Sales Executive','Employee']:Group.objects.get_or_create(name=role)
        d,_=Department.objects.get_or_create(name='Sales')
        u,_=User.objects.get_or_create(username='demo-sales',defaults={'is_active':False})
        u.groups.add(Group.objects.get(name='Sales Executive'))
        e,_=Employee.objects.get_or_create(user=u,defaults=dict(name='Demo employee',department=d,designation='Executive',email='demo@example.com'))
        c,_=Customer.objects.get_or_create(email='customer@example.com',defaults=dict(name='Sample customer',company='Example Ltd',assigned_to=e))
        Lead.objects.get_or_create(email='lead@example.com',defaults=dict(name='Sample lead',source='Website',assigned_to=e))
        Sale.objects.get_or_create(title='Sample sale',defaults=dict(customer=c,amount=25000,date=timezone.localdate(),status='Won',assigned_to=e))
        Task.objects.get_or_create(title='Sample task',defaults=dict(deadline=timezone.now(),assigned_to=e))
        self.stdout.write(self.style.SUCCESS('Sample records created.'))
