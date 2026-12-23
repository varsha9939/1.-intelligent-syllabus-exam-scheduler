from django.db import models

class Faculty(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    department = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)

    def __str__(self):
        return self.name

class Student(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    course = models.CharField(max_length=100)
    semester = models.IntegerField()
    roll_number = models.CharField(max_length=20, unique=True)

    def __str__(self):
        return self.name    

class Subject(models.Model):
    name = models.CharField(max_length=100)
    subject_code = models.CharField(max_length=20, unique=True)
    course = models.CharField(max_length=100)
    semester = models.IntegerField()

    def __str__(self):
        return self.name

class Classroom(models.Model):
    room_number = models.CharField(max_length=20, unique=True)
    capacity = models.IntegerField()
    building = models.CharField(max_length=100)

    def __str__(self):
        return self.room_number

class SyllabusProgress(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE)
    total_topics = models.IntegerField()
    completed_topics = models.IntegerField(default=0)
    progress_date = models.DateField(auto_now=True)

    def __str__(self):
        return self.subject.name

class Exam(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE)
    classroom = models.ForeignKey(Classroom, on_delete=models.CASCADE)
    exam_date = models.DateField()
    exam_time = models.TimeField()

    def __str__(self):
        return self.subject.name

class TimeSlot(models.Model):
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()

    def __str__(self):
        return f"{self.date} - {self.start_time} to {self.end_time}"

# Create your models here.
