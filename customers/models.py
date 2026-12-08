from django.db import models
from dashboard.models import Record
class Customer(Record):
    name=models.CharField(max_length=120)
    email=models.EmailField()
    phone=models.CharField(max_length=30,blank=True)
    company=models.CharField(max_length=120,blank=True)
    category=models.CharField(max_length=30,choices=[('Individual','Individual'),('Business','Business'),('Enterprise','Enterprise')],default='Business')
    notes=models.TextField(blank=True)
    assigned_to=models.ForeignKey('employees.Employee',on_delete=models.SET_NULL,null=True,blank=True)
    def __str__(self): return self.name
