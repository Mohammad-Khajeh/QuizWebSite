from django.urls import path
from . import views

app_name = "results"

urlpatterns = [
    path("my_results/", views.my_results_view, name="my_results"),
	path("api/attempts-window/", views.attempts_window_view, name="attempts_window")
]