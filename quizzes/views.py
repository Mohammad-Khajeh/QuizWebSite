from django.http import HttpResponse
from config.decorators import required_role

app_name = "quizzes"

@required_role("student")
def available_quizzes_view(request):
    return HttpResponse("صفحه آزمون‌های قابل دسترس")


@required_role("teacher")
def manage_quizzes_view(request):
    return HttpResponse("صفحه مدیریت آزمون‌ها")