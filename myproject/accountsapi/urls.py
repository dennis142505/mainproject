from django.urls import path
from . import views
from .views import cancel_appointment
from .views import doctors_by_department

urlpatterns = [
        path('signup/',views.Signup,name='Signup_api'),
        path('login/',views.login,name='login_api'),
        # path('doctor/',views.doctorlist,name='doctor_api'),
        path('doctor-update/<int:pk>/', views.update_doctor, name='update_doctor_api'),
        
        path("user-detail/<int:id>/", views.user_detail, name="user_detail_by_id_api"),

       path("doctor/<int:pk>/", views.doctor_detail, name="doctor_detail_api"),

        # urls.py
        path("user-detail/",views.user_detail, name="user_detail_api"),
        path('appointment-create/', views.create_appointment, name='create_appointment_api'),
        path('appointment-present/', views.present_appointments, name='present_appointments_api'),
        path('appointment-previous/', views.previous_appointments, name='previous_appointments_api'),
        path('profile-update/', views.update_profile, name='update_profile_api'),
        path('password-update/', views.update_password, name='update_password_api'),
        # path('create-ortho-doctor/', views.create_ortho_doctor, name='create_ortho_doctor_api'),
        # path('ortho-doctor-list/', views.ortho_specialist_list, name='ortho_specialist_list_api'),
        path('appointment-cancel/<int:pk>/', cancel_appointment, name='appointment-cancel_api'),
       path('doctors/<str:department>/', views.doctors_by_department, name='doctors_by_department_api'),


        
        ]

