from django.db import models
from enum import Enum
from django import forms
from django.core.exceptions import ValidationError


################### Department choice ################

class DepartmentChoice(Enum):
    Default='Click to Choose'
    CSE='Computer Science Engineering'
    IS='Information Science'
    AI='Artificial Intelligence'

################### domain choice ################
# class DomainChoice(Enum):
#     AI_ML='Artificial Intelligent & Machine Learning'
#     DBMS='Database Management System'
#     Computer_graphics='Computer Graphics'
#     web_development='Web Development'
#     app_development='App Development'
#     Data_Science='Data Science'
#     Cyber_Security='Cyber Security'
#     others='Others'

####################### Domain model ##################################

class Domian(models.Model):
    name = models.CharField(max_length=100) 
    # description = models.CharField(max_length=200)
    logo=models.FileField(upload_to='domain_img/')

    def __str__(self):
        return self.name


#################  Validation for the report size #######################

def validate_file_size(value):
        limit = 3 * 1024 * 1024  # 10MB in bytes
        if value.size > limit:
            raise ValidationError("Uploaded file exceeds maximum size (3MB)")


# DepartmentChoice1 = tuple((i.name, i.value) for i in DepartmentChoice.objects.all())
DEPARTMENT_CHOICES = [(choice.name, choice.value) for choice in DepartmentChoice]

############ report upload form #####################

class UploadReportForm(models.Model):
    project_domain=models.ManyToManyField(Domian,related_name='projects')    #for the use in views we use related name for object
    title=models.CharField(max_length=100)
    department=models.CharField(max_length=50,choices=(DEPARTMENT_CHOICES))
    report=models.FileField(upload_to='reports/',validators=[validate_file_size])
    # upload_at=models.

    def __str__(self):
        return self.title