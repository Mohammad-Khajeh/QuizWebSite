from django.urls import path
from . import views

app_name = "classes"

urlpatterns = [
    path("request-membership/", views.request_membership_view, name="request_membership"),
    path("my/", views.my_classes_view, name="my_classes"),
    path("managed/", views.managed_classes_view, name="managed_classes"),
    path("management/", views.manage_classes_view, name="manage_classes"),
    path("management/membership-requests/", views.membership_requests_view, name="membership_requests"),
	path(
	"management/create/",
		views.create_new_class_view,
		name="create_new_class"
	),
]