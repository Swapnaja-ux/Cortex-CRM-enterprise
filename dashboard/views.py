from django.apps import apps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.contrib import messages
from django.db import transaction
from django.db.models import Q,Sum,Count
from django.db.models.deletion import ProtectedError
from django.db.models.functions import TruncMonth
from django.forms import modelform_factory, DateInput, DateTimeInput
from django.core.paginator import Paginator
from django.shortcuts import render,redirect,get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.http import HttpResponse
from .models import Activity
import csv,io
MODULES={'customers':('customers','Customer'),'leads':('leads','Lead'),'employees':('employees','Employee'),'departments':('employees','Department'),'tasks':('tasks','Task'),'sales':('sales','Sale'),'followups':('followups','FollowUp'),'notifications':('notifications','Notification')}
def role(u):
    if u.is_superuser:return 'Super Admin'
    for r in ['Admin','Manager','Sales Executive','Employee']:
        if u.groups.filter(name=r).exists():return r
    return 'Employee'
def allowed(u,k,write=False):
    r=role(u)
    if k=='notifications':return True
    if r in ['Super Admin','Admin']:return True
    if k in ['employees','departments']:return not write and (r=='Manager' or k=='employees')
    if r=='Manager':return True
    if r=='Sales Executive':return k in ['customers','leads','tasks','sales','followups']
    return k in ['tasks','followups'] or (k in ['customers','leads'] and not write)
def navigation(request):
    return {'navigation':[(k,k.title()) for k in MODULES if request.user.is_authenticated and allowed(request.user,k)],'role_name':role(request.user) if request.user.is_authenticated else ''}
def scope(u,k):
    if k not in MODULES or not allowed(u,k):raise PermissionDenied
    m=apps.get_model(*MODULES[k]); qs=m.objects.all(); r=role(u)
    if k=='notifications':return qs.filter(user=u)
    if r in ['Super Admin','Admin','Manager']:return qs
    if k=='employees':return qs.filter(user=u)
    return qs.filter(assigned_to__user=u)
def log(u,s):Activity.objects.create(user=u,description=s[:250])
@login_required
def records(request,k):
    qs=scope(request.user,k); q=request.GET.get('q',''); status=request.GET.get('status',''); fields=[f for f in qs.model._meta.fields if f.name not in ['id','created_at','updated_at','notes']]; search=Q()
    for f in fields:
        if f.get_internal_type() in ['CharField','EmailField','TextField']:search |= Q(**{f.name+'__icontains':q})
    if q:qs=qs.filter(search) if search else qs.none()
    choices=[]
    if any(f.name=='status' for f in fields):
        choices=qs.model._meta.get_field('status').choices
        if status:qs=qs.filter(status=status)
    page=Paginator(qs.order_by('-pk'),15).get_page(request.GET.get('page'))
    return render(request,'records.html',dict(k=k,fields=[f.verbose_name for f in fields],rows=[(o,[getattr(o,f.name) for f in fields]) for o in page],page=page,q=q,status=status,choices=choices,write=allowed(request.user,k,True)))
@login_required
def detail(request,k,pk):
    o=get_object_or_404(scope(request.user,k),pk=pk)
    history=[]
    if k=='customers':
        for module in ['sales','followups','leads']:
            if allowed(request.user,module):history.extend(scope(request.user,module).filter(customer=o))
    return render(request,'detail.html',dict(k=k,obj=o,values=[(f.verbose_name,getattr(o,f.name)) for f in o._meta.fields if f.name!='id'],history=history,write=allowed(request.user,k,True)))
@login_required
def edit(request,k,pk=None):
    qs=scope(request.user,k)
    if not allowed(request.user,k,True):raise PermissionDenied
    o=get_object_or_404(qs,pk=pk) if pk else None
    restricted=role(request.user) not in ['Super Admin','Admin','Manager']
    if restricted and k in ['tasks','followups'] and not pk:raise PermissionDenied
    exclude=['created_at','updated_at']+(['assigned_to'] if restricted else [])+(['customer'] if k=='leads' else [])+(['user'] if k=='notifications' else [])
    if restricted and k in ['tasks','followups']:exclude += ['title','deadline','scheduled_at','priority','customer','lead']
    form=modelform_factory(qs.model,exclude=exclude)(request.POST or None,instance=o)
    for name,field in form.fields.items():
        if name in ['date','deadline','scheduled_at']:
            field.widget=DateInput(attrs={'type':'date'}) if name=='date' else DateTimeInput(attrs={'type':'datetime-local'},format='%Y-%m-%dT%H:%M')
        if restricted and name in ['customer','lead']:field.queryset=scope(request.user,{'customer':'customers','lead':'leads'}[name])
    if request.method=='POST' and form.is_valid():
        with transaction.atomic():
            obj=form.save(commit=False)
            if k=='notifications':obj.user=request.user
            elif restricted and not pk:
                employee=apps.get_model('employees','Employee').objects.filter(user=request.user).first()
                if not employee:raise PermissionDenied
                obj.assigned_to=employee
            obj.save();log(request.user,f'Saved {k}: {obj}')
            if k in ['tasks','leads','followups'] and obj.assigned_to_id:
                apps.get_model('notifications','Notification').objects.create(user=obj.assigned_to.user,message=f'{k.title()} updated: {obj}')
        messages.success(request,'Record saved.');return redirect('records',k=k)
    return render(request,'form.html',dict(form=form,k=k,obj=o))
@login_required
def delete(request,k,pk):
    if not allowed(request.user,k,True) or (role(request.user) not in ['Super Admin','Admin','Manager'] and k in ['tasks','followups']):raise PermissionDenied
    o=get_object_or_404(scope(request.user,k),pk=pk)
    if request.method=='POST':
        try:
            with transaction.atomic():log(request.user,f'Deleted {k}: {o}');o.delete()
            messages.success(request,'Record deleted.')
        except ProtectedError:messages.error(request,'This record has dependent records and cannot be deleted.')
        return redirect('records',k=k)
    return render(request,'delete.html',dict(obj=o,k=k))
@login_required
@require_POST
def convert(request,pk):
    if not allowed(request.user,'leads',True):raise PermissionDenied
    with transaction.atomic():
        lead=get_object_or_404(scope(request.user,'leads').select_for_update(),pk=pk)
        if not lead.customer_id:
            lead.customer=apps.get_model('customers','Customer').objects.create(name=lead.name,email=lead.email,company=lead.company,assigned_to=lead.assigned_to)
        lead.status='Converted';lead.save();log(request.user,f'Converted lead {lead}')
    return redirect('detail',k='leads',pk=pk)
def safe(u,k):
    return scope(u,k) if allowed(u,k) else apps.get_model(*MODULES[k]).objects.none()
def analytics(u):
    c=safe(u,'customers');l=safe(u,'leads');s=safe(u,'sales');t=safe(u,'tasks'); now=timezone.localdate(); won=s.filter(status='Won')
    monthly=list(won.annotate(month=TruncMonth('date')).values('month').annotate(total=Sum('amount')).order_by('month'))
    stages=list(l.values('status').annotate(total=Count('pk')).order_by('status'))
    growth=list(c.annotate(month=TruncMonth('created_at')).values('month').annotate(total=Count('pk')).order_by('month'))
    return dict(cards=[('Customers',c.count()),('Leads',l.count()),('Active leads',l.exclude(status__in=['Converted','Lost']).count()),('Employees',safe(u,'employees').count()),('Monthly revenue',won.filter(date__year=now.year,date__month=now.month).aggregate(x=Sum('amount'))['x'] or 0),('Pending tasks',t.exclude(status='Completed').count())],recent=c.order_by('-pk')[:5],activities=(Activity.objects.all() if role(u) in ['Super Admin','Admin','Manager'] else Activity.objects.filter(user=u)).order_by('-pk')[:8],charts=[{'title':'Monthly revenue','labels':[x['month'].strftime('%Y-%m') for x in monthly],'values':[float(x['total']) for x in monthly],'type':'line'},{'title':'Lead conversion','labels':[x['status'] for x in stages],'values':[x['total'] for x in stages],'type':'doughnut'},{'title':'Customer growth','labels':[x['month'].strftime('%Y-%m') for x in growth],'values':[x['total'] for x in growth],'type':'bar'}],upcoming=safe(u,'followups').filter(status='Upcoming').order_by('scheduled_at')[:5])
@login_required
def home(request):return render(request,'dashboard.html',analytics(request.user))
@login_required
def search(request):
    q=request.GET.get('q','').strip(); results=[]
    if q:
        for k in MODULES:
            if not allowed(request.user,k):continue
            qs=scope(request.user,k); condition=Q()
            for f in qs.model._meta.fields:
                if f.get_internal_type() in ['CharField','EmailField','TextField']:condition |= Q(**{f.name+'__icontains':q})
            if condition:results.extend((k,o) for o in qs.filter(condition)[:10])
    return render(request,'search.html',dict(results=results,q=q))
@login_required
def reports(request):
    if role(request.user)=='Employee':raise PermissionDenied
    data=analytics(request.user); sales=safe(request.user,'sales').filter(status='Won'); year=request.GET.get('year',''); month=request.GET.get('month','')
    if year.isdigit() and 1<=int(year)<=9999:sales=sales.filter(date__year=int(year))
    if month.isdigit() and 1<=int(month)<=12:sales=sales.filter(date__month=int(month))
    rows=[['Metric','Value']]+[[str(k),str(v)] for k,v in data['cards']]
    for chart in data['charts']:rows.extend([[chart['title']+' '+str(k),str(v)] for k,v in zip(chart['labels'],chart['values'])])
    rows.extend([['Sales '+str(x['assigned_to__name'] or 'Unassigned'),str(x['total'])] for x in sales.values('assigned_to__name').annotate(total=Sum('amount'))]);rows.append(['Filtered sales revenue',str(sales.aggregate(x=Sum('amount'))['x'] or 0)])
    fmt=request.GET.get('export')
    if fmt=='csv':
        response=HttpResponse(content_type='text/csv',headers={'Content-Disposition':'attachment; filename="report.csv"'});csv.writer(response).writerows([["'"+v if v.startswith(('=','+','-','@')) else v for v in row] for row in rows]);return response
    if fmt=='pdf':
        from reportlab.platypus import SimpleDocTemplate,Table,Paragraph
        from reportlab.lib.styles import getSampleStyleSheet
        buffer=io.BytesIO();SimpleDocTemplate(buffer).build([Paragraph('Cortex CRM report',getSampleStyleSheet()['Title']),Table(rows,repeatRows=1)]);return HttpResponse(buffer.getvalue(),content_type='application/pdf',headers={'Content-Disposition':'attachment; filename="report.pdf"'})
    return render(request,'reports.html',dict(data,rows=rows[1:],year=year,month=month))
