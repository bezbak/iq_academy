from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('qr/<str:token>/', views.verify, name='verify'),
    path('download/<str:token>/', views.download_pdf, name='download'),
]
