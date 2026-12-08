from django.db import models
from dashboard.models import Record
class Task(Record):
    title=models.CharField(max_length=150)
    notes=models.TextField(blank=True)
    deadline=models.DateTimeField()
    assigned_to=models.ForeignKey('employees.Employee',on_delete=models.SET_NULL,null=True,blank=True)
    priority=models.CharField(max_length=10,choices=[('Low','Low'),('Medium','Medium'),('High','High')],default='Medium')
    status=models.CharField(max_length=30,choices=[('Pending', 'Pending'), ('In progress', 'In progress'), ('Completed', 'Completed')],default='Pending')
    def __str__(self): return self.title
