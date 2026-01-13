from rest_framework import serializers
from accounts.models import doctor
from accounts.models import User
from accounts.models import appoinments


class doctorSerializer(serializers.ModelSerializer):
    class Meta:
        model = doctor
        fields = '__all__'

class userSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id",
            "name",
            "email",
            "dob",
            "gender",
            "contact",   # ✅ THIS IS THE FIX
            "address",
            "image",
        ]

class appointmentSerializer(serializers.ModelSerializer):
    time = serializers.TimeField(
        input_formats=['%H:%M'],  # Accept "10:30"
        format='%H:%M'             # Output in same format
    )

    class Meta:
        model = appoinments
        fields = "__all__"
        read_only_fields = ["patient"]
