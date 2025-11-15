from django import forms
from .models import UploadReportForm,Domian,DepartmentChoice,DEPARTMENT_CHOICES

class UploadingForm(forms.ModelForm):
    class Meta:
        model=UploadReportForm
        fields='__all__'

    project_domain = forms.ModelMultipleChoiceField(queryset=Domian.objects.all(),widget=forms.CheckboxSelectMultiple(attrs={'class':"form-check-label"}))
    title=forms.CharField(label='Title',widget=forms.TextInput(attrs={'class':"form-control"}))
    department=forms.ChoiceField(label='Department',choices=DEPARTMENT_CHOICES,widget=forms.Select(attrs={'class':"form-select"}))
    report=forms.FileField(label='Report',widget=forms.FileInput(attrs={'class':"form-control"}))

