from django.http import JsonResponse

from .rectangle import Rectangle


def home(request):
    return JsonResponse(
        {
            "assignment": "AccuKnox Django Trainee",
            "answers": {
                "Q1": "Signals are synchronous by default.",
                "Q2": "Receivers run in the same thread as the caller by default.",
                "Q3": "Receivers run in the same DB transaction as the caller by default.",
            },
            "rectangle_demo": list(Rectangle(10, 5)),
            "run_tests": "python manage.py test",
            "run_demo": "python manage.py run_assignment_demo",
        }
    )
