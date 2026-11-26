from django.urls import path
from . import views
urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("department/<slug:department>/", views.department, name="department"),
    path("parcels/new/", views.parcel_create, name="parcel_create"),
    path("parcels/<int:pk>/", views.parcel_detail, name="parcel_detail"),
    path("parcels/<int:pk>/edit/", views.parcel_update, name="parcel_update"),
    path("parcels/<int:pk>/stage/", views.stage_update, name="stage_update"),
    path("tracking/", views.track_parcel, name="track_parcel"),
]
