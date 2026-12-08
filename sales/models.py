from django.db import models
from dashboard.models import Record
from django.core.validators import MinValueValidator
class Sale(Record):
    title=models.CharField(max_length=150)
    customer=models.ForeignKey('customers.Customer',on_delete=models.PROTECT)
    amount=models.DecimalField(max_digits=14,decimal_places=2,validators=[MinValueValidator(0)])
    date=models.DateField()
    assigned_to=models.ForeignKey('employees.Employee',on_delete=models.SET_NULL,null=True,blank=True)
    status=models.CharField(max_length=30,choices=[('Open', 'Open'), ('Won', 'Won'), ('Lost', 'Lost')],default='Open')
    class Meta:
        constraints=[models.CheckConstraint(condition=models.Q(amount__gte=0),name='positive_sale_amount')]
    def __str__(self): return self.title
