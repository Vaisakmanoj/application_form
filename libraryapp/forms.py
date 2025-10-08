
from django import forms
from .models import Rental
from .models import LIBRARYUSER 



class BookSearchForm(forms.Form):
    search_query = forms.CharField(
        label='',
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter book title or author name',
            'class': 'form-control'  
        })
    )




class RentalForm(forms.ModelForm):
    class Meta:
        model = Rental
        fields = ['rental_date', 'return_date']
        widgets = {
            'rental_date': forms.DateInput(attrs={'type': 'date'}),
            'return_date': forms.DateInput(attrs={'type': 'date'}),
        }


 

