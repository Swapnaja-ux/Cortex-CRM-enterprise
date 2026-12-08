from django.db import models
class Record(models.Model):
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    class Meta:
        abstract=True
class Activity(Record):
    user=models.ForeignKey('auth.User',on_delete=models.SET_NULL,null=True)
    description=models.CharField(max_length=250)
    def __str__(self): return self.description
