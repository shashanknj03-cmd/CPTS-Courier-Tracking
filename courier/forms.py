from django import forms
from .models import Parcel, BookingCounter, SortingHub, LineHaulTransit, Delivery
class ParcelForm(forms.ModelForm):
    class Meta:
        model = Parcel
        fields = ["sender_name","sender_phone","sender_address","receiver_name","receiver_phone","receiver_address","origin_city","destination_city","parcel_description","weight_kg","service_type","expected_delivery"]
        widgets = {"sender_address":forms.Textarea(attrs={"rows":2}),"receiver_address":forms.Textarea(attrs={"rows":2}),"expected_delivery":forms.DateInput(attrs={"type":"date"})}
class BookingForm(forms.ModelForm):
    class Meta:
        model = BookingCounter
        fields = ["counter_code","payment_mode","amount_paid","remarks"]
class SortingForm(forms.ModelForm):
    class Meta:
        model = SortingHub
        fields = ["hub_name","bin_or_bag_number","remarks"]
class TransitForm(forms.ModelForm):
    class Meta:
        model = LineHaulTransit
        fields = ["vehicle_number","origin_hub","destination_hub","departure_time","arrival_time","transit_status","remarks"]
        widgets = {"departure_time":forms.DateTimeInput(attrs={"type":"datetime-local"}),"arrival_time":forms.DateTimeInput(attrs={"type":"datetime-local"})}
class DeliveryForm(forms.ModelForm):
    class Meta:
        model = Delivery
        fields = ["delivery_agent","agent_phone","delivery_attempts","delivery_status","proof_of_delivery","delivered_at","remarks"]
        widgets = {"delivered_at":forms.DateTimeInput(attrs={"type":"datetime-local"})}
