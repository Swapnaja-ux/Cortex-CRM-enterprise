from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.forms import modelform_factory
from django.shortcuts import render,redirect
from django.contrib import messages
@login_required
def profile(request):
    form=modelform_factory(User,fields=['first_name','last_name','email'])(request.POST or None,instance=request.user)
    if request.method=='POST' and form.is_valid():form.save();messages.success(request,'Profile saved.');return redirect('profile')
    return render(request,'profile.html',{'form':form})
