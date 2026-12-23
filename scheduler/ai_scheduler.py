
from ortools.sat.python import cp_model
from django.db import transaction

from .models import Exam, TimeSlot, Student, Classroom


def generate_ai_timetable():

    exams = list(
        Exam.objects.select_related(
            "subject", "faculty", "classroom"
        )
    )

    slots = list(
        TimeSlot.objects.all().order_by("date", "start_time")
    )

    classrooms = list(Classroom.objects.all())

    if not exams:
        return False, "No exams available."

    if not slots:
        return False, "No time slots available."

    if not classrooms:
        return False, "No classrooms available."

    # Count students for each exam's course and semester
    student_counts = {}

    for i, exam in enumerate(exams):
        student_counts[i] = Student.objects.filter(
            course=exam.subject.course,
            semester=exam.subject.semester
        ).count()

    # Find classrooms with sufficient capacity
    eligible_rooms = {}

    for i in range(len(exams)):
        eligible_rooms[i] = [
            room for room in classrooms
            if room.capacity >= student_counts[i]
        ]

        if not eligible_rooms[i]:
            return False, (
                f"No classroom has enough capacity for "
                f"{exams[i].subject.name}."
            )

    model = cp_model.CpModel()

    # Decision variables: exam + time slot + classroom
    assign = {}

    for i in range(len(exams)):
        for j in range(len(slots)):
            for room in eligible_rooms[i]:
                assign[i, j, room.id] = model.NewBoolVar(
                    f"exam_{i}_slot_{j}_room_{room.id}"
                )

    # Every exam must get exactly one slot and classroom
    for i in range(len(exams)):
        model.Add(
            sum(
                assign[i, j, room.id]
                for j in range(len(slots))
                for room in eligible_rooms[i]
            ) == 1
        )

    # Check whether two time slots overlap
    def slots_overlap(slot1, slot2):
        return (
            slot1.date == slot2.date
            and slot1.start_time < slot2.end_time
            and slot2.start_time < slot1.end_time
        )

    # Prevent faculty and same-semester clashes
    # Prevent classroom clashes
    for i in range(len(exams)):
        for k in range(i + 1, len(exams)):

            same_faculty = (
                exams[i].faculty_id == exams[k].faculty_id
            )

            same_student_group = (
                exams[i].subject.course == exams[k].subject.course
                and exams[i].subject.semester
                == exams[k].subject.semester
            )

            for j, slot1 in enumerate(slots):
                for l, slot2 in enumerate(slots):

                    if not slots_overlap(slot1, slot2):
                        continue

                    # Faculty and student group constraints
                    if same_faculty or same_student_group:
                        model.Add(
                            sum(
                                assign[i, j, room.id]
                                for room in eligible_rooms[i]
                            )
                            +
                            sum(
                                assign[k, l, room.id]
                                for room in eligible_rooms[k]
                            )
                            <= 1
                        )

                    # Classroom cannot be used by two exams
                    for room in eligible_rooms[i]:
                        if room in eligible_rooms[k]:
                            model.Add(
                                assign[i, j, room.id]
                                + assign[k, l, room.id]
                                <= 1
                            )

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 10

    status = solver.Solve(model)

    if status not in (
        cp_model.OPTIMAL,
        cp_model.FEASIBLE
    ):
        return False, "No valid timetable could be generated."

    # Save generated timetable
    with transaction.atomic():

        for i, exam in enumerate(exams):
            for j, slot in enumerate(slots):
                for room in eligible_rooms[i]:

                    if solver.Value(assign[i, j, room.id]) == 1:

                        exam.exam_date = slot.date
                        exam.exam_time = slot.start_time
                        exam.classroom = room

                        exam.save(
                            update_fields=[
                                "exam_date",
                                "exam_time",
                                "classroom"
                            ]
                        )

                        break

    return True, "AI timetable generated successfully!"

