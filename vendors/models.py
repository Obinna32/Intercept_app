from django.db import models
from users.models import User # Assuming User is in users.models

class Vendor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='vendor_profile')
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    contact_email = models.EmailField()
    contact_phone = models.CharField(max_length=20)
    # Certification upload path (will store file path)
    certification_proof = models.FileField(upload_to='vendor_certs/') 
    is_verified = models.BooleanField(default=False) # Admin verification of cert
    # University associated with the vendor (a vendor might serve specific unis)
    university = models.CharField(max_length=100, blank=True, null=True) 

    def __str__(self):
        return self.name