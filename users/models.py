from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    # We'll use Django's default User model with minor extensions if needed.
    # For now, AbstractUser is sufficient. We might add user_type later.
    USER_TYPE_CHOICES = (
        ("student", "Student"),
        ("link", "Link Delivery Agent"),
        ("vendor", "Vendor"), # For potential future admin-controlled vendor users
    )
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES, default="student")
    opay_account_id = models.CharField(max_length=50, blank=True, null=True, help_text="OPay Account ID for transactions")

    class Meta:
        verbose_name = 'user'
        verbose_name_plural = 'users'

class HealthProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='health_profile')
    has_peptic_ulcer = models.BooleanField(default=False)
    has_diabetes = models.BooleanField(default=False)
    is_lactose_intolerant = models.BooleanField(default=False)
    # Add more common conditions as needed
    other_conditions = models.TextField(blank=True, help_text="Comma-separated list of other conditions")
    allergies = models.TextField(blank=True, help_text="Comma-separated list of allergies")

    def __str__(self):
        return f"Health Profile for {self.user.username}"

class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    university = models.CharField(max_length=100) # e.g., "Unilag", "Covenant"
    # Potentially add campus/hostel for finer delivery location
    student_id_verified = models.BooleanField(default=False) # For future verification

    def __str__(self):
        return f"Student Profile for {self.user.username} ({self.university})"