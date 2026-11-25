from django.http import HttpResponse
from config.decorators import required_role

app_name = "classes"

@required_role("normal")
def request_membership_view(request):
    return HttpResponse("صفحه درخواست عضویت در کلاس")


@required_role("student")
def my_classes_view(request):
    return HttpResponse("صفحه کلاس‌های من")


@required_role("teacher")
def managed_classes_view(request):
    return HttpResponse("صفحه کلاس‌های تحت مدیریت معلم")


@required_role("admin")
def manage_classes_view(request):
    return HttpResponse("صفحه مدیریت کلاس‌ها")


@required_role("admin")
def membership_requests_view(request):
    return HttpResponse("صفحه درخواست‌های عضویت")