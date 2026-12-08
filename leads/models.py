from django.db import models
from dashboard.models import Record
class Lead(Record):
    name=models.CharField(max_length=120)
    email=models.EmailField()
    company=models.CharField(max_length=120,blank=True)
    source=models.CharField(max_length=100)
    customer=models.ForeignKey('customers.Customer',null=True,blank=True,on_delete=models.SET_NULL)
    assigned_to=models.ForeignKey('employees.Employee',on_delete=models.SET_NULL,null=True,blank=True)
    priority=models.CharField(max_length=10,choices=[('Low','Low'),('Medium','Medium'),('High','High')],default='Medium')
    status=models.CharField(max_length=30,choices=[('New', 'New'), ('Contacted', 'Contacted'), ('Qualified', 'Qualified'), ('Proposal', 'Proposal'), ('Negotiation', 'Negotiation'), ('Converted', 'Converted'), ('Lost', 'Lost')],default='New')
    def __str__(self): return self.name
