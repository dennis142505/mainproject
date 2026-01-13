from django.shortcuts import render
from django.utils.timezone import now
from django.db.models import Count, Q
from django.http import JsonResponse


from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib import messages
from .models import doctor
from django.utils import timezone
from accounts.models import User
from accounts.models import appoinments
from django.shortcuts import get_object_or_404,redirect




def login_page(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        if not email or not password:
            messages.error(request, "Email and password are required.")
            return render(request, "login.html")

        user = authenticate(request, email=email, password=password)

        if user is not None:
            login(request, user)

            # ✅ Redirect based on role
            if user.is_admin:
                return redirect("/doctors/")


        else:
            messages.error(request, "Invalid email or password.")

    return render(request, "login.html")




def doctor_ui(request):
    doctors =doctor.objects.all  # Replace with actual query to fetch doctors

    return render(request, "doctor_list.html", {'doctors': doctors})
    


def user_ui(request):
      users = User.objects.all()
    
    # Pass the users to the template 
      context = {
        'users': users
    }
    
    # Render the template
      return render(request, 'view_users.html', context)




def user_profile(request, id):
    user = get_object_or_404(User, id=id)
    appointments = appoinments.objects.filter(user=user).order_by("-date")

    return render(request, "user_profile.html", {
        "user": user,
        "appointments": appointments
    })

def report_ui(request):
    current_month = now().month
    current_year = now().year

    # Filter doctors where viewed_at is in current month
    doctors = doctor.objects.filter(
        viewed_at__month=current_month,
        viewed_at__year=current_year
    )

    # Optional: annotate count (always 1 per doctor in this design)
    doctors = doctors.annotate(monthly_views=Count('id'))

    return render(request, "report.html", {
        "month": now().strftime("%B %Y"),
        "doctors": doctors
    })






def add_doctor(request):
    specializations = [
          "Gastro Sciences",
          "Pulmonology",
        "Cardiologist",
        "Dentist",
        "Neurologists",
        "Orthopedics",
        "Pediatrician",
        "Dermatologist",
        "Gynecologist",
        "Psychiatrist",
        "ENT ",
    ]

    if request.method == "POST":
        doctor_name = request.POST.get("doctor_name")
        specialization = request.POST.get("specialization")
        department = request.POST.get("department")
        experience = request.POST.get("experience")
        contact = request.POST.get("contact")
        available_date = request.POST.get("available_date")
        image = request.FILES.get("image")

        # Must assign a user
        user = User.objects.first()  # Or request.user if you want the logged-in user

        # Convert experience to integer
        experience = int(experience) if experience else 0

        doctor.objects.create(
            user=user,
            doctor_name=doctor_name,
            specialization=specialization,
            department=department,
            experience=experience,
            contant=contact,
            available_date=available_date or None,
            image=image,
            viewed_at=timezone.now()
        )

        return redirect("/doctors/")  # Or reverse('doctors-list')

    return render(request, "accounts/add_doctors.html", {"specializations": specializations})

def user_profile(request, id):
    user = get_object_or_404(User, id=id)

    appointments = appoinments.objects.filter(
        patient=user
    ).order_by("-date")

    return render(request, "user_profile.html", {
        "user": user,
        "appointments": appointments
    })




 # use the exact model name from your models.py


# views.py




from django.urls import reverse

def edit_doctor(request, pk):
    doctor_instance = get_object_or_404(doctor, pk=pk)

    specializations = [
        "Gastro Sciences",
        "Pulmonology",

        "Cardiologist",
        "Dentist",
        "Neurologists",
        "Orthopedics",
        "Pediatrician",
        "Dermatologist",
        "Gynecologist",
        "Psychiatrist",
        "ENT",
    ]

    if request.method == "POST":
        # Update fields from POST
        doctor_instance.doctor_name = request.POST.get(
            "doctor_name", doctor_instance.doctor_name
        )
        doctor_instance.department = request.POST.get(
            "department", doctor_instance.department
        )
        doctor_instance.specialization = request.POST.get(
            "specialization", doctor_instance.specialization
        )
        doctor_instance.experience = request.POST.get(
            "experience", doctor_instance.experience
        )
        doctor_instance.available_date = request.POST.get(
            "available_date"
        ) or doctor_instance.available_date
        doctor_instance.contant = request.POST.get(
            "contact", doctor_instance.contant
        )

        # Handle file upload
        if "image" in request.FILES:
            doctor_instance.image = request.FILES["image"]

        doctor_instance.save()

        return redirect(reverse("doctors-list"))

    return render(
        request,
        "accounts/edit_doctors.html",
        {
            "doctor": doctor_instance,
            "specializations": specializations,
        },
    )


def doctor_detail(request, id):
    # Correct: use the model class Doctor
    doctors = get_object_or_404(doctor, id=id)

    # Increment views
    doctors.views += 1
    doctors.save()

    # Render template
    return render(request, "doctors_view.html", {"doctor": doctors})
def delete_doctor(request, id):
    doctor_obj = get_object_or_404(doctor, id=id)

    if request.method == "POST":
        doctor_obj.delete()
        return redirect('doctors-list')

    return render(request, 'delete_doctor.html', {'doctor': doctor_obj})

def doctors_by_department(request, department):
    doctors = doctor.objects.filter(specialization__iexact=department)

    data = []
    for d in doctors:
        data.append({
            "id": d.id,
            "doctor_name": d.doctor_name,
            "specialization": d.specialization,
            "experience": d.experience,
            "contant": d.contant,
        })

    return JsonResponse(data, safe=False)
