from django.http import HttpResponse
from config.decorators import required_role

app_name = "results"

@required_role("student")
def my_results_view(request):
    return HttpResponse("صفحه نتایج آزمون‌های من")