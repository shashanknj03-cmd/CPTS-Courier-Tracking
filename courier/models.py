import random
from django.conf import settings
from django.db import models

STATUSES = ["Booked", "At Sorting Hub", "In Transit", "Out for Delivery", "Delivered", "Delivery Failed"]

def new_tracking_number():
    while True:
        n = "CPT" + "".join(random.choices("0123456789", k=9))
        if not Parcel.objects.filter(tracking_number=n).exists():
            return n

class Parcel(models.Model):
    SERVICE = [("Standard", "Standard"), ("Express", "Express"), ("Overnight", "Overnight")]
    tracking_number = models.CharField(max_length=20, unique=True, editable=False)
    sender_name = models.CharField(max_length=100)
    sender_phone = models.CharField(max_length=20)
    sender_address = models.TextField()
    receiver_name = models.CharField(max_length=100)
    receiver_phone = models.CharField(max_length=20)
    receiver_address = models.TextField()
    origin_city = models.CharField(max_length=60)
    destination_city = models.CharField(max_length=60)
    parcel_description = models.CharField(max_length=200)
    weight_kg = models.DecimalField(max_digits=7, decimal_places=2)
    service_type = models.CharField(max_length=20, choices=SERVICE, default="Standard")
    expected_delivery = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, default="Booked")
    booked_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    delivered_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if not self.tracking_number:
            self.tracking_number = new_tracking_number()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.tracking_number

    @property
    def stage_index(self):
        """0-3 position on the booking > sorting > transit > delivery line."""
        return {"Booked": 0, "At Sorting Hub": 1, "In Transit": 2,
                "Out for Delivery": 3, "Delivered": 4, "Delivery Failed": 3}.get(self.status, 0)

class BookingCounter(models.Model):
    PAYMENT = [("Cash", "Cash"), ("UPI", "UPI"), ("Card", "Card")]
    parcel = models.OneToOneField(Parcel, on_delete=models.CASCADE, related_name="booking_record")
    counter_code = models.CharField(max_length=30)
    payment_mode = models.CharField(max_length=10, choices=PAYMENT, default="Cash")
    amount_paid = models.DecimalField(max_digits=9, decimal_places=2, default=0)
    remarks = models.CharField(max_length=200, blank=True)

class SortingHub(models.Model):
    parcel = models.OneToOneField(Parcel, on_delete=models.CASCADE, related_name="sorting_record")
    hub_name = models.CharField(max_length=80)
    bin_or_bag_number = models.CharField(max_length=30, blank=True)
    remarks = models.CharField(max_length=200, blank=True)

class LineHaulTransit(models.Model):
    STATUS = [("Departed", "Departed"), ("In Transit", "In Transit"), ("Arrived", "Arrived")]
    parcel = models.OneToOneField(Parcel, on_delete=models.CASCADE, related_name="transit_record")
    vehicle_number = models.CharField(max_length=30)
    origin_hub = models.CharField(max_length=80)
    destination_hub = models.CharField(max_length=80)
    departure_time = models.DateTimeField(null=True, blank=True)
    arrival_time = models.DateTimeField(null=True, blank=True)
    transit_status = models.CharField(max_length=20, choices=STATUS, default="Departed")
    remarks = models.CharField(max_length=200, blank=True)

class Delivery(models.Model):
    STATUS = [("Out for Delivery", "Out for Delivery"), ("Delivered", "Delivered"), ("Failed", "Failed")]
    parcel = models.OneToOneField(Parcel, on_delete=models.CASCADE, related_name="delivery_record")
    delivery_agent = models.CharField(max_length=100)
    agent_phone = models.CharField(max_length=20, blank=True)
    delivery_attempts = models.PositiveSmallIntegerField(default=1)
    delivery_status = models.CharField(max_length=20, choices=STATUS, default="Out for Delivery")
    proof_of_delivery = models.CharField("Proof of delivery (name of person who received it)", max_length=150, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    remarks = models.CharField(max_length=200, blank=True)

class TrackingEvent(models.Model):
    parcel = models.ForeignKey(Parcel, on_delete=models.CASCADE, related_name="events")
    status = models.CharField(max_length=20)
    location = models.CharField(max_length=100, blank=True)
    description = models.CharField(max_length=200, blank=True)
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
