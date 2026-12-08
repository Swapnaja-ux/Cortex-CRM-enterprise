from django.db import models
from dashboard.models import Record
class Notification(Record):
    user=models.ForeignKey('auth.User',on_delete=models.CASCADE)
    message=models.CharField(max_length=250)
    read=models.BooleanField(default=False)
    def __str__(self): return self.message
