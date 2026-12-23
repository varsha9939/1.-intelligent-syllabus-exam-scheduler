from django.contrib import admin
from .models import Faculty, Student, Subject, Classroom, SyllabusProgress, Exam, TimeSlot

admin.site.register(Faculty)
admin.site.register(Student)
admin.site.register(Subject)
admin.site.register(Classroom)
admin.site.register(SyllabusProgress)
admin.site.register(Exam)
admin.site.register(TimeSlot)


# Register your models here.
