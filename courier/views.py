from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from .models import Parcel, BookingCounter, SortingHub, LineHaulTransit, Delivery, TrackingEvent
from .forms import ParcelForm, BookingForm, SortingForm, TransitForm, DeliveryForm

DEPARTMENTS = {
    "booking-counter": "Booking Counter",
    "sorting-hub": "Sorting Hub",
    "line-haul-transit": "Line Haul Transit",
    "delivery": "Delivery",
}
FORMS = {
    "booking-counter": (BookingForm, BookingCounter, "booking_record", "Booked"),
    "sorting-hub": (SortingForm, SortingHub, "sorting_record", "At Sorting Hub"),
    "line-haul-transit": (TransitForm, LineHaulTransit, "transit_record", "In Transit"),
    "delivery": (DeliveryForm, Delivery, "delivery_record", "Out for Delivery"),
}

@login_required
def dashboard(request):
    parcels = Parcel.objects.all()
    q = request.GET.get("q", "").strip()
    if q:
        parcels = parcels.filter(Q(tracking_number__icontains=q)|Q(sender_name__icontains=q)|Q(receiver_name__icontains=q))
    stats = {
        "total": Parcel.objects.count(), "booked": Parcel.objects.filter(status="Booked").count(),
        "transit": Parcel.objects.filter(status="In Transit").count(),
        "delivered": Parcel.objects.filter(status="Delivered").count(),
    }
    return render(request, "courier/dashboard.html", {"parcels":parcels[:10],"stats":stats,"q":q,"departments":DEPARTMENTS.items()})

@login_required
def department(request, department):
    if department not in DEPARTMENTS:
        return redirect("dashboard")
    status_map = {
        "booking-counter": ["Booked"],
        "sorting-hub": ["At Sorting Hub"],
        "line-haul-transit": ["In Transit"],
        "delivery": ["Out for Delivery", "Delivery Failed"],
    }
    parcels = Parcel.objects.filter(status__in=status_map[department])
    q = request.GET.get("q","").strip()
    if q:
        parcels = parcels.filter(Q(tracking_number__icontains=q)|Q(sender_name__icontains=q)|Q(receiver_name__icontains=q))
    return render(request,"courier/department.html",{"parcels":parcels,"department_name":DEPARTMENTS[department],"department":department,"q":q,"departments":DEPARTMENTS.items()})

@login_required
def parcel_create(request):
    form = ParcelForm(request.POST or None)
    booking_form = BookingForm(request.POST or None)
    if request.method == "POST" and all([form.is_valid(), booking_form.is_valid()]):
        parcel = form.save(commit=False)
        parcel.booked_by = request.user
        parcel.save()
        booking = booking_form.save(commit=False)
        booking.parcel = parcel
        booking.save()
        TrackingEvent.objects.create(parcel=parcel,status="Booked",location=parcel.origin_city,description="Parcel booked at counter.",updated_by=request.user)
        messages.success(request, f"Parcel booked. Tracking number: {parcel.tracking_number}")
        return redirect("parcel_detail",pk=parcel.pk)
    return render(request,"courier/parcel_form.html",{"form":form,"booking_form":booking_form,"heading":"Book a parcel","departments":DEPARTMENTS.items()})

@login_required
def parcel_update(request, pk):
    parcel = get_object_or_404(Parcel,pk=pk)
    form = ParcelForm(request.POST or None,instance=parcel)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request,"Parcel details updated.")
        return redirect("parcel_detail",pk=parcel.pk)
    return render(request,"courier/parcel_form.html",{"form":form,"heading":"Update parcel","departments":DEPARTMENTS.items()})

@login_required
def parcel_detail(request, pk):
    parcel = get_object_or_404(Parcel,pk=pk)
    return render(request,"courier/parcel_detail.html",{"parcel":parcel,"departments":DEPARTMENTS.items()})

@login_required
def stage_update(request, pk):
    parcel = get_object_or_404(Parcel,pk=pk)
    department = request.GET.get("department") or request.POST.get("department")
    if department not in FORMS:
        return redirect("parcel_detail",pk=parcel.pk)
    FormClass, ModelClass, related_name, new_status = FORMS[department]
    existing = getattr(parcel,related_name,None)
    form = FormClass(request.POST or None,instance=existing)
    if request.method == "POST" and form.is_valid():
        stage = form.save(commit=False)
        stage.parcel = parcel
        stage.save()
        parcel.status = new_status
        if department == "delivery":
            if stage.delivery_status == "Delivered":
                parcel.status = "Delivered"
                parcel.delivered_at = timezone.now()
                stage.delivered_at = parcel.delivered_at
                stage.save()
            elif stage.delivery_status == "Failed":
                parcel.status = "Delivery Failed"
        if department == "line-haul-transit" and stage.transit_status == "Arrived":
            parcel.status = "At Sorting Hub"
        parcel.save()
        TrackingEvent.objects.create(parcel=parcel,status=parcel.status,location=stage_location(stage,parcel),description=f"{DEPARTMENTS[department]} updated.",updated_by=request.user)
        messages.success(request,f"{DEPARTMENTS[department]} record saved.")
        return redirect("parcel_detail",pk=parcel.pk)
    return render(request,"courier/stage_form.html",{"form":form,"parcel":parcel,"department_name":DEPARTMENTS[department],"department":department,"departments":DEPARTMENTS.items()})

def stage_location(stage, parcel):
    return getattr(stage,"hub_name",None) or getattr(stage,"destination_hub",None) or parcel.destination_city

def track_parcel(request):
    tracking_number = request.GET.get("tracking_number","").strip()
    parcel = Parcel.objects.filter(tracking_number__iexact=tracking_number).first() if tracking_number else None
    return render(request,"courier/track.html",{"parcel":parcel,"tracking_number":tracking_number,"departments":DEPARTMENTS.items()})
