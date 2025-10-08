from django.db import models
from django.contrib.auth.models import AbstractUser
from datetime import timedelta, date
from django.utils import timezone




class CustomUser(AbstractUser):
    USER_TYPE_CHOICES = (
        ('1', 'Admin'),
        ('2', 'user'),
    )

    user_type = models.CharField(max_length=1, choices=USER_TYPE_CHOICES)
    status = models.CharField(max_length=255, default='pending')

    def get_user_type_display(self):
        return dict(self.USER_TYPE_CHOICES).get(self.user_type, 'Unknown')
    
class CATEGORY(models.Model):
    c_name=models.CharField(max_length=255,null=True)




    




# class BOOK(models.Model):
#     p_cat=models.ForeignKey(CATEGORY,on_delete=models.CASCADE,null=True)
#     title = models.CharField(max_length=200)
#     author = models.CharField(max_length=200)
#     count = models.PositiveIntegerField(default=0)
#     price = models.IntegerField()
#     book_demo =models.FileField(upload_to='files/',blank=True,null=True)
class BOOK(models.Model):
    p_cat = models.ForeignKey(CATEGORY, on_delete=models.CASCADE, null=True)
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=200)
    count = models.PositiveIntegerField(default=0)
    price = models.IntegerField()
    book_demo = models.FileField(upload_to='files/', blank=True, null=True)
    available = models.BooleanField(default=True)  

    

    def __str__(self):
        return self.title
    

class CART(models.Model):
    c_user=models.ForeignKey(CustomUser,on_delete=models.CASCADE,null=True)
    c_prdt=models.ForeignKey(BOOK,on_delete=models.CASCADE,null=True)
    c_qty=models.IntegerField(default=1)

    #rent working

# Assuming you're using the default User model


class Rental(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    book = models.ForeignKey(BOOK, on_delete=models.CASCADE)
    rental_date = models.DateField()
    return_date = models.DateField(null=True, blank=True)
    fine = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    fine_paid = models.BooleanField(default=False)
    damage_loss_fine_paid = models.BooleanField(default=False) 
    damage_loss_fine_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    reported_damage_or_lost = models.BooleanField(default=False)
    returned = models.BooleanField(default=False)
    lost_date = models.DateField(null=True, blank=True)
    lost_fine_paid = models.BooleanField(default=False)

    def calculate_fine(self):
        if not self.returned and self.return_date and self.return_date < timezone.now().date():
            days_overdue = (timezone.now().date() - self.return_date).days
            self.fine = days_overdue * 1.00
            self.save()

    def calculate_damage_loss_fine(self):
        # Assuming the book has a price field
        if self.reported_damage_or_lost and not self.damage_loss_fine_paid:
            self.damage_loss_fine_amount = self.book.price + 200.00
            self.save()

    def report_damage_or_loss(self):
        self.reported_damage_or_lost = True
        self.damage_loss_fine_amount = 200.00  # Set damage/loss fine
        self.save()

    def apply_damage_fine(self):
        # Apply the damage/loss fine to the return fine column
        self.fine += self.damage_loss_fine_amount
        self.damage_loss_fine_paid = True
        self.save()

    def __str__(self):
        return f"{self.user.username} rented {self.book.title} from {self.rental_date} to {self.return_date}"


class LIBRARYUSER(models.Model):
    t_user=models.ForeignKey(CustomUser,on_delete=models.CASCADE,null=True)
    t_age=models.IntegerField(null=True)
    t_phnno=models.CharField(max_length=255,null=True)
    t_pht=models.ImageField(upload_to="image/",null=True)
    rentals = models.ManyToManyField(Rental, related_name='rentals')  # Example relationship



class PurchaseHistory(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    book = models.ForeignKey(BOOK, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    purchase_date = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.user.username} - {self.book.title} - {self.purchase_date.strftime('%Y-%m-%d %H:%M:%S')}"




