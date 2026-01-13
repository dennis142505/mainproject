from django.contrib import admin
from django.urls import path,include
from accounts.views import login_page
from accounts.views import doctor_ui
from accounts.views import user_ui
from accounts.views import report_ui
from accounts.views import add_doctor

from accounts.views import edit_doctor
from accounts.views import doctor_detail
from accounts import views
from django.conf import settings

from django.conf.urls.static import static



urlpatterns = [
    path('login/', views.login_page, name='login'),

    # Doctors
    path('doctors/', views.doctor_ui, name='doctors-list'),

    # Users
    path('users/', views.user_ui, name='users-list'),  # ✅ change name
    path("users/<int:id>/", views.user_profile, name="user_profile"),

    # Reports
    path('reports/', views.report_ui, name='reports-list'),  # ✅ change name

    # Add/Edit Doctor
    path('add-doctor/', views.add_doctor, name='add-doctor'),
    path("doctor/edit/<int:pk>/", views.edit_doctor, name="edit-doctor"),
  

    


    path('doctor-detail/<int:id>/', views.doctor_detail, name='doctor-detail'),
    path('doctor/delete/<int:id>/', views.delete_doctor, name='delete-doctor'),
    path('doctors/<str:department>/', views.doctors_by_department, name='doctors_by_department'),
 


    path('accountsapi/', include('accountsapi.urls')),
]
urlpatterns += static(settings.MEDIA_URL, document_root = settings.MEDIA_ROOT)
