from django import forms
from .models import Badget

class BadgetForm(forms.ModelForm):
    class Meta:
        model = Badget
        fields = '__all__'


