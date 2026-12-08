from django.db import models
from dashboard.models import Record
from django.core.exceptions import ValidationError
class FollowUp(Record):
    title=models.CharField(max_length=150)
    customer=models.ForeignKey('customers.Customer',on_delete=models.CASCADE,null=True,blank=True)
    lead=models.ForeignKey('leads.Lead',on_delete=models.CASCADE,null=True,blank=True)
    scheduled_at=models.DateTimeField()
    notes=models.TextField(blank=True)
    assigned_to=models.ForeignKey('employees.Employee',on_delete=models.SET_NULL,null=True,blank=True)
    status=models.CharField(max_length=30,choices=[('Upcoming', 'Upcoming'), ('Completed', 'Completed'), ('Cancelled', 'Cancelled')],default='Upcoming')
    def clean(self):
        if not self.customer_id and not self.lead_id: raise ValidationError('Choose a customer or lead.')
    def __str__(self): return self.title
