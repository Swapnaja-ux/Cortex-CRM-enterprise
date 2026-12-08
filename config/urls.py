from django.contrib import admin
from django.urls import path,include
from dashboard import views as v
from accounts.views import profile
urlpatterns=[path('admin/',admin.site.urls),path('accounts/',include('django.contrib.auth.urls')),path('profile/',profile,name='profile'),path('',v.home,name='home'),path('search/',v.search,name='search'),path('reports/',v.reports,name='reports'),path('records/<str:k>/',v.records,name='records'),path('records/<str:k>/new/',v.edit,name='new'),path('records/<str:k>/<int:pk>/',v.detail,name='detail'),path('records/<str:k>/<int:pk>/edit/',v.edit,name='edit'),path('records/<str:k>/<int:pk>/delete/',v.delete,name='delete'),path('leads/<int:pk>/convert/',v.convert,name='convert')]
