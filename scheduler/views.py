from django.shortcuts import render
from django.contrib.auth import authenticate, login
from django.shortcuts import redirect
from .models import Faculty, Student, Subject, Classroom, SyllabusProgress, Exam, TimeSlot
from django.http import HttpResponse
from .ai_scheduler import generate_ai_timetable
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

def home(request):
    return render(request, 'home.html')

def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("dashboard")

    return render(request, "login.html")

def dashboard(request):
    return render(request, 'dashboard.html')



def faculty_list(request):
    error = ""

    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        department = request.POST.get("department")
        phone = request.POST.get("phone")

        if Faculty.objects.filter(email=email).exists():
            error = "This email is already registered."

        else:
            Faculty.objects.create(
                name=name,
                email=email,
                department=department,
                phone=phone
            )

            return redirect("faculty")

    faculties = Faculty.objects.all()

    return render(request, 'faculty.html', {
        'faculties': faculties,
        'error': error
    })





def student_list(request):
    error = ""

    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        course = request.POST.get("course")
        semester = request.POST.get("semester")
        roll_number = request.POST.get("roll_number")

        if Student.objects.filter(email=email).exists():
            error = "This email is already registered."

        elif Student.objects.filter(roll_number=roll_number).exists():
            error = "This roll number is already registered."

        else:
            Student.objects.create(
                name=name,
                email=email,
                course=course,
                semester=semester,
                roll_number=roll_number
            )

            return redirect("students")

    students = Student.objects.all()

    return render(request, 'students.html', {
        'students': students,
        'error': error
    })




def subject_list(request):
    error = ""

    if request.method == "POST":
        name = request.POST.get("name")
        subject_code = request.POST.get("subject_code")
        course = request.POST.get("course")
        semester = request.POST.get("semester")

        if Subject.objects.filter(subject_code=subject_code).exists():
            error = "This subject code is already registered."

        else:
            Subject.objects.create(
                name=name,
                subject_code=subject_code,
                course=course,
                semester=semester
            )

            return redirect("subjects")

    subjects = Subject.objects.all()

    return render(request, 'subjects.html', {
        'subjects': subjects,
        'error': error
    })




def classroom_list(request):
    error = ""

    if request.method == "POST":
        room_number = request.POST.get("room_number")
        capacity = request.POST.get("capacity")
        building = request.POST.get("building")

        if Classroom.objects.filter(room_number=room_number).exists():
            error = "This room number is already registered."

        else:
            Classroom.objects.create(
                room_number=room_number,
                capacity=capacity,
                building=building
            )

            return redirect("classrooms")

    classrooms = Classroom.objects.all()

    return render(request, 'classrooms.html', {
        'classrooms': classrooms,
        'error': error
    })






def syllabus_progress(request):
    error = ""

    if request.method == "POST":
        subject_id = request.POST.get("subject")
        faculty_id = request.POST.get("faculty")
        total_topics = request.POST.get("total_topics")
        completed_topics = request.POST.get("completed_topics")

        try:
            total = int(total_topics)
            completed = int(completed_topics)

            if total <= 0:
                error = "Total topics must be greater than zero."

            elif completed < 0:
                error = "Completed topics cannot be negative."

            elif completed > total:
                error = "Completed topics cannot exceed total topics."

            elif not subject_id or not faculty_id:
                error = "Please select both subject and faculty."

            else:
                SyllabusProgress.objects.create(
                    subject_id=subject_id,
                    faculty_id=faculty_id,
                    total_topics=total,
                    completed_topics=completed
                )
                return redirect("syllabus_progress")

        except (ValueError, TypeError):
            error = "Please enter valid numbers for topics."

    progress = SyllabusProgress.objects.all()
    subjects = Subject.objects.all()
    faculties = Faculty.objects.all()

    return render(request, 'syllabus_progress.html', {
        'progress': progress,
        'subjects': subjects,
        'faculties': faculties,
        'error': error
    })




def exam_list(request):
    error = ""

    if request.method == "POST":
        subject_id = request.POST.get("subject")
        faculty_id = request.POST.get("faculty")
        classroom_id = request.POST.get("classroom")
        exam_date = request.POST.get("exam_date")
        exam_time = request.POST.get("exam_time")

        if not TimeSlot.objects.filter(
            date=exam_date,
            start_time__lte=exam_time,
            end_time__gt=exam_time
        ).exists():
            error = "Please select a time within an available time slot."

        elif Exam.objects.filter(
            exam_date=exam_date,
            exam_time=exam_time,
            faculty_id=faculty_id
        ).exists():
            error = "This faculty already has an exam at this time."

        elif Exam.objects.filter(
            exam_date=exam_date,
            exam_time=exam_time,
            classroom_id=classroom_id
        ).exists():
            error = "This classroom is already booked at this time."

        else:
            Exam.objects.create(
                subject_id=subject_id,
                faculty_id=faculty_id,
                classroom_id=classroom_id,
                exam_date=exam_date,
                exam_time=exam_time
            )

            return redirect("exams")

    exams = Exam.objects.all()
    subjects = Subject.objects.all()
    faculties = Faculty.objects.all()
    classrooms = Classroom.objects.all()

    return render(request, 'exams.html', {
        'exams': exams,
        'subjects': subjects,
        'faculties': faculties,
        'classrooms': classrooms,
        'error': error
    })


def generate_ai_timetable_view(request):
    success, message = generate_ai_timetable()

    exams = Exam.objects.select_related(
        "subject", "faculty", "classroom"
    ).order_by("exam_date", "exam_time")

    return render(request, "ai_timetable.html", {
        "success": success,
        "message": message,
        "exams": exams
    })

def download_timetable_pdf(request):

    exams = Exam.objects.select_related(
        "subject", "faculty", "classroom"
    ).order_by("exam_date", "exam_time")

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="AI_Exam_Timetable.pdf"'

    doc = SimpleDocTemplate(
        response,
        pagesize=landscape(A4)
    )

    styles = getSampleStyleSheet()
    elements = []

    title = Paragraph("AI Generated Exam Timetable", styles["Title"])
    elements.append(title)
    elements.append(Spacer(1, 20))

    data = [
        ["Subject", "Faculty", "Classroom", "Exam Date", "Exam Time"]
    ]

    for exam in exams:
        data.append([
            exam.subject.name,
            exam.faculty.name,
            exam.classroom.room_number,
            str(exam.exam_date),
            str(exam.exam_time)
        ])

    table = Table(data, repeatRows=1)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 1, colors.black),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("PADDING", (0, 0), (-1, -1), 10),
    ]))

    elements.append(table)
    doc.build(elements)

    return response

def time_slot_list(request):
    if request.method == "POST":
        date = request.POST.get("date")
        start_time = request.POST.get("start_time")
        end_time = request.POST.get("end_time")

        TimeSlot.objects.create(
            date=date,
            start_time=start_time,
            end_time=end_time
        )

        return redirect("time_slots")

    time_slots = TimeSlot.objects.all().order_by("date", "start_time")

    return render(request, 'time_slots.html', {
        'time_slots': time_slots
    })