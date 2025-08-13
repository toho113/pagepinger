from django import forms
from .models import Query

class QueryForm(forms.ModelForm):
    class Meta:
        model = Query
        fields = ['url', 'regex', 'interval', 'is_active', 'use_selenium']
