from django.db import models
from django.utils import timezone
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager

# Custom user manager
class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password): 
        user = self.create_user(email, password) 
        user.is_admin = True 
        User.is_superuser = True 
        user.save(using=self._db) 
        return user 
# Custom User model
class User(AbstractBaseUser):
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=255)
    dob = models.DateField(null=True, blank=True)
    address = models.TextField(blank=True)
    contact = models.CharField(max_length=15, blank=True, null=True)
    image = models.FileField(upload_to='', blank=True)
    gender = models.CharField(max_length=10, blank=True)
    is_admin = models.BooleanField(default=False)

    objects = UserManager()

    USERNAME_FIELD = 'email'
   

   
# Doctor model (optional, or just use User)
class doctor(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    department = models.CharField(max_length=100)
    specialization = models.CharField(max_length=100)
    experience = models.IntegerField()
    doctor_name=models.CharField(max_length=250)
    image = models.FileField(upload_to='', blank=True)
    available_date = models.DateField(blank=True, null=True)
    contant=models.CharField(max_length=300, blank=True)
    viewed_at = models.DateTimeField(default=timezone.now)
    views = models.PositiveIntegerField(default=0)


    



# Appointment model
class appoinments(models.Model):
    doctor = models.ForeignKey(
        doctor,
        on_delete=models.CASCADE,
        related_name="doctor_appointments",
        null=True,
        blank=True
    )
    patient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="patient_appointments",
        null=True,
        blank=True
    )

    date = models.DateField(null=True, blank=True)
    time = models.TimeField(null=True, blank=True)

    status = models.CharField(
        max_length=50,
        default="pending"   # ✅ ADD THIS
    )


    
