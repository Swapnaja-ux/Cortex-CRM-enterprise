from django.db import models
from dashboard.models import Record
class Department(Record):
    name=models.CharField(max_length=100,unique=True)
    def __str__(self): return self.name
class Employee(Record):
    user=models.OneToOneField('auth.User',on_delete=models.PROTECT)
    name=models.CharField(max_length=120)
    department=models.ForeignKey(Department,on_delete=models.PROTECT)
    designation=models.CharField(max_length=100)
    email=models.EmailField()
    phone=models.CharField(max_length=30,blank=True)
    status=models.CharField(max_length=30,choices=[('Active', 'Active'), ('Inactive', 'Inactive')],default='Active')
    def __str__(self): return self.name
