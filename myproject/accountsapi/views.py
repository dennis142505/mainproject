from django.shortcuts import render
from django.http import JsonResponse
from accounts.models import User
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.contrib.auth import  login
from django.http import HttpResponse
from django.contrib.auth import authenticate
from rest_framework.authtoken.models import Token
from rest_framework.status import HTTP_200_OK, HTTP_400_BAD_REQUEST, HTTP_404_NOT_FOUND
from .serializers import doctorSerializer
from accounts.models import doctor   
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from rest_framework import status
from .serializers import userSerializer
from accounts.models import appoinments
from .serializers import appointmentSerializer
from django.utils import timezone
from datetime import date







# Create your views here.


@api_view(['POST'])
@permission_classes([AllowAny])
def Signup(request):
    email = request.data.get("email")
    password = request.data.get("password")
    name = request.data.get("name")
    contact = request.data.get("contact")
    address = request.data.get("address")
    gender = request.data.get("gender")
    dob = request.data.get("dob")  # ✅ Add this

    if not email or not password or not name:
        return Response({"message": "Name, Email, and Password are required"}, status=400)

    if User.objects.filter(email=email).exists():
        return Response({"message": "Email already exists"}, status=400)

    user = User.objects.create_user(
        email=email,
        password=password,
        name=name,
        contact=contact,   # ✅ Add this
        address=address,
        gender=gender,
        dob=dob          # ✅ Add this
    )

    serializer = userSerializer(user)
    return Response({"message": "Signup successful!", "user": serializer.data}, status=201)



@api_view(["POST"])
@permission_classes((AllowAny,))
def login(request):
    email = request.data.get("email")
    password = request.data.get("password")
    if email is None or password is None:
        return Response({'error': 'Please provide both username and password'},
                        status=HTTP_400_BAD_REQUEST)
    user = authenticate(email=email, password=password)
    if not user:
        return Response({'error': 'Invalid Credentials'},
                        status=HTTP_404_NOT_FOUND)
    token, _ = Token.objects.get_or_create(user=user)
    return Response({'token': token.key},status=HTTP_200_OK)

# @api_view(['GET'])
# @permission_classes([IsAuthenticated])
# def doctorlist(request):
#     item = doctor.objects.all()
#     print(item)
#     serializer = doctorSerializer(item, many=True)
#     return Response(serializer.data)

@api_view(['PUT'])
@permission_classes((AllowAny,))
def update_doctor(request, pk):
    doctors = get_object_or_404(doctor, pk=pk)
    serializer = doctorSerializer(doctors)
    return Response(serializer.data)

@api_view(['PUT'])
@permission_classes((AllowAny,))
def user_detail(request, pk):
    users = get_object_or_404(User, pk=pk)
    serializer = userSerializer(users)
    return Response(serializer.data)

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def user_detail(request):
    serializer = userSerializer(request.user, context={"request": request})
    return Response(serializer.data)




@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_appointment(request):
    data = request.data.copy()
    doctor_id = data.get("doctor")

    if not doctor_id:
        return Response({"doctor": ["This field is required."]}, status=400)

    try:
        doctor_instance = doctor.objects.get(id=doctor_id)  # ✅ fetch doctor model
    except doctor.DoesNotExist:
        return Response({"doctor": ["Doctor not found."]}, status=404)

    serializer = appointmentSerializer(data=data)
    if serializer.is_valid():
        serializer.save(
            patient=request.user,        # logged-in user
            doctor=doctor_instance       # doctor model instance
        )
        return Response(serializer.data, status=201)

    print("SERIALIZER ERRORS:", serializer.errors)
    return Response(serializer.errors, status=400)





    
# PRESENT (UPCOMING) APPOINTMENTS
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def present_appointments(request):
    today = date.today()
    appointments = appoinments.objects.filter(
        patient=request.user,
        date__gte=today
    ).order_by('date', 'time')

    serializer = appointmentSerializer(appointments, many=True)
    return Response(serializer.data)


# PREVIOUS (PAST) APPOINTMENTS
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def previous_appointments(request):
    today = date.today()

    try:
        # ✅ Use patient=request.user because that’s the field in your model
        appointments = appoinments.objects.filter(
            patient=request.user,
            date__lt=today
        ).order_by('-date', '-time')

        serializer = appointmentSerializer(appointments, many=True)
        return Response(serializer.data)

    except Exception as e:
        print("Error fetching previous appointments:", e)
        return Response({"error": str(e)}, status=500)
    
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def cancel_appointment(request, pk):
    """
    Cancel an upcoming appointment for the logged-in user.
    """
    try:
        # Make sure the appointment belongs to the logged-in user
        appointment = appoinments.objects.get(id=pk, patient=request.user)
    except appoinments.DoesNotExist:
        return Response({"error": "Appointment not found"}, status=404)

    # Optional: Only allow canceling future appointments
    if appointment.date < date.today():
        return Response({"error": "Cannot cancel past appointments"}, status=400)

    appointment.delete()
    return Response({"message": "Appointment canceled successfully"}, status=204)

# profile update
@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def update_profile(request):
    user = request.user

    email = request.data.get("email")
    name = request.data.get("name")
    contact = request.data.get("contact")
    address = request.data.get("address")
    gender = request.data.get("gender")
    dob = request.data.get("dob")          # ✅ ADD
    image = request.FILES.get("image")     # ✅ ADD

    # Email validation
    if email:
        if User.objects.exclude(id=user.id).filter(email=email).exists():
            return Response(
                {"message": "Email already in use"},
                status=400
            )
        user.email = email

    if name:
        user.name = name

    if contact:
        user.contact = contact   # ✅ FIX FIELD NAME

    if address:
        user.address = address

    if gender:
        user.gender = gender

    if dob:
        user.dob = dob            # ✅ FIX DOB

    if image:
        user.image = image        # ✅ FIX IMAGE

    user.save()

    return Response(
        {"message": "Profile updated successfully"},
        status=200
    )


# password update

@api_view(["PUT"])
@permission_classes([IsAuthenticated])
def update_password(request):
    user = request.user

    old_password = request.data.get("old_password")
    new_password = request.data.get("new_password")
    confirm_password = request.data.get("confirm_password")

    if not old_password or not new_password or not confirm_password:
        return Response({"message": "All fields are required"}, status=400)

    if not user.check_password(old_password):
        return Response({"message": "Old password is incorrect"}, status=400)

    if new_password != confirm_password:
        return Response({"message": "Passwords do not match"}, status=400)

    user.set_password(new_password)
    user.save()

    return Response({"message": "Password updated successfully"}, status=200)

# @api_view(['POST'])
# @permission_classes([IsAuthenticated])
# def create_ortho_doctor(request):
#     user = request.user

#     doctor_name = request.data.get("doctor_name")
#     experience = request.data.get("experience")
#     image = request.FILES.get("image")

#     if not doctor_name or not experience:
#         return Response(
#             {"message": "doctor_name and experience are required"},
#             status=400
#         )

#     doctors = doctor.objects.create(
#         user=user,
#         doctor_name=doctor_name,
#         specialization="Orthopedics",   # 🔒 fixed ortho
#         experience=experience,
#         image=image
#     )

#     return Response(
#         {"message": "Ortho specialist doctor saved successfully"},
#         status=201
#     )

# @api_view(['GET'])
# @permission_classes([AllowAny])
# def ortho_specialist_list(request):
#     doctors = doctor.objects.filter(
#         specialization__icontains="ortho"
#     )

#     return Response([
#         {
#             "id": d.id,
#             "doctor_name": d.doctor_name,
#             "experience": d.experience,
#             "image": request.build_absolute_uri(d.image.url) if d.image else None
#         }
#         for d in doctors
#     ], status=200)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def doctor_detail(request, pk):
    try:
        doc = doctor.objects.get(pk=pk)
    except doctor.DoesNotExist:
        return Response({"error": "Doctor not found"}, status=404)

    serializer = doctorSerializer(doc)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([AllowAny])
def doctors_by_department(request, department):
    try:
        doctors = doctor.objects.filter(specialization__iexact=department.strip())
        data = [
            {
                "id": d.id,
                "doctor_name": d.doctor_name,
                "specialization": d.specialization,
                "experience": d.experience,
                "contant": d.contant,
                "image": d.image.url if d.image else None
            }
            for d in doctors
        ]
        if not data:
            return Response({"error": "No doctors found in this department."}, status=404)

        return Response(data)  # ✅ Must use DRF Response, not JsonResponse
    except Exception as e:
        return Response({"error": str(e)}, status=500)
    

@api_view(['GET'])
@permission_classes([AllowAny])
def doctors_by_department(request, department):
    try:
        doctors = doctor.objects.filter(specialization__iexact=department.strip())
        data = [
            {
                "id": d.id,
                "doctor_name": d.doctor_name,
                "specialization": d.specialization,
                "experience": d.experience,
                "contant": d.contant,
                "image": d.image.url if d.image else None
            }
            for d in doctors
        ]
        if not data:
            return Response({"error": "No doctors found in this department."}, status=404)

        return Response(data)  # ✅ Must use DRF Response, not JsonResponse
    except Exception as e:
        return Response({"error": str(e)}, status=500)