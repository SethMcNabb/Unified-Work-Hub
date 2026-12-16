from django.urls import path
from . import views

urlpatterns = [
    path('', views.queue_view, name='queue_view'),
    path('workload/<int:pk>/', views.workload_detail, name='workload_detail'),
    path('summary/', views.summary_view, name='summary_view'),
]