from django.contrib.auth.models import User
from django.db import models

# Create your models here.

class Flats(models.Model):
    block = models.CharField(max_length=50)
    flat_number = models.CharField(max_length=20)


class Residents(models.Model):
    AUTH_USER=models.OneToOneField(User, on_delete=models.CASCADE)
    FLAT=models.ForeignKey(Flats,on_delete=models.CASCADE)
    name=models.CharField(max_length=100)
    email=models.CharField(max_length=100)
    phoneno=models.BigIntegerField()
    pincode=models.BigIntegerField()
    state=models.CharField(max_length=100)
    district=models.CharField(max_length=100)
    img=models.CharField(max_length=100)
    join_date=models.CharField(max_length=100)




class ExtraCharges(models.Model):
    RESIDENT = models.ForeignKey(Residents, on_delete=models.CASCADE,default="")
    description = models.CharField(max_length=255)
    amount = models.CharField(max_length=100)
    date = models.CharField(max_length=100)
    file=models.ImageField()


class Notifications(models.Model):
    RESIDENTS = models.ForeignKey(Residents, on_delete=models.CASCADE,default="")
    message = models.CharField(max_length=255)
    created_at = models.DateTimeField()



class Payments(models.Model):
    ExtraCharges=models.ForeignKey(ExtraCharges,on_delete=models.CASCADE)
    RESIDENTS = models.ForeignKey(Residents, on_delete=models.CASCADE,default="")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.CharField(max_length=100)
    status = models.CharField(max_length=20)



class Complaints(models.Model):
    RESIDENTS = models.ForeignKey(Residents, on_delete=models.CASCADE,default="")
    category = models.CharField(max_length=50)
    priority = models.CharField(max_length=20)
    complaint = models.CharField(max_length=255)
    reply=models .CharField(max_length=225)
    status = models.CharField(max_length=20)
    date = models.CharField(max_length=100)



class Expenses(models.Model):
    RESIDENTS = models.ForeignKey(Residents, on_delete=models.CASCADE, default="")
    category = models.CharField(max_length=100)
    description = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    expense_date = models.DateField()
    paid_by = models.CharField(max_length=50)





class Invoice(models.Model):
    invoice_number = models.CharField(max_length=50, unique=True)
    USER = models.ForeignKey(User,on_delete=models.CASCADE)
    invoice_file = models.CharField(max_length=150)
    date = models.DateTimeField()



















