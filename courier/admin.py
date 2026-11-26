from django.contrib import admin
from .models import Parcel, BookingCounter, SortingHub, LineHaulTransit, Delivery, TrackingEvent
for m in (Parcel, BookingCounter, SortingHub, LineHaulTransit, Delivery, TrackingEvent):
    admin.site.register(m)
