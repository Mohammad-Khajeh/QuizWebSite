from django.urls import path
from . import views

app_name = "results"

urlpatterns = [
    path("my/", views.my_results_view, name="my_results"),
]