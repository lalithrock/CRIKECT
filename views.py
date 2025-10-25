from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate
from django.contrib import messages
from .models import Si
from .forms import BookingForm, SignupForm
from datetime import date, timedelta, time, datetime

def home(request):
    sports = [s[0] for s in Si.SPORT_CHOICES]
    return render(request, 'home.html', {'sports': sports})



@login_required(login_url='login')
def games_view(request):
    sports = [s[0] for s in Si.SPORT_CHOICES]
    return render(request, 'games.html', {'sports': sports})


def time_view(request, sport):
    today = date.today()
    days = [today + timedelta(days=i) for i in range(2)]
    slot_ranges = [(time(h, 0), time(h + 1, 0)) for h in range(7, 23)]
    availability = []

    for d in days:
        day_slots = []
        for start, end in slot_ranges:
            booked = Si.objects.filter(date=d, start_time=start, end_time=end, sport_type=sport).exists()
            day_slots.append({
                'start': start.strftime("%H:%M"),
                'end': end.strftime("%H:%M"),
                'status': 'Unavailable' if booked else 'Available'
            })
        availability.append({'date': d, 'slots': day_slots})

    return render(request, 'time.html', {'availability': availability, 'sport': sport})



def book_view(request):
    if request.method == "POST":
        sport_type = request.POST.get("sport") or request.POST.get("sport_type") or ''
        selected_slots = {k: v for k, v in request.POST.lists() if k.startswith('slots_')}

        if not selected_slots:
            messages.error(request, "Please select at least one slot.")
            return redirect('time', sport=sport_type or 'Cricket')
        total_slots = sum(len(v) for v in selected_slots.values())
        total_amount = total_slots * 500 

        return render(request, 'book.html', {
            'sport_type': sport_type,
            'selected_slots': selected_slots,
            'total_amount': total_amount
        })
    return redirect('games')

def payment_view(request):
    if request.method == 'POST':
        sport_type = request.POST.get('sport_type', '').strip()
        name = request.POST.get('name', '').strip()
        phone = request.POST.get('phone', '').strip()
        email = request.POST.get('email', '').strip()
        booking_type = request.POST.get('booking_type', 'Casual')
        selected_slots = {k: v for k, v in request.POST.lists() if k.startswith('slots_')}

        if not all([name, phone, email]):
            messages.error(request, "Please fill all fields.")
            return render(request, 'book.html', {'sport_type': sport_type, 'selected_slots': selected_slots})

        total_slots = sum(len(v) for v in selected_slots.values())
        if total_slots > 3:
            messages.error(request, "You can book up to 3 slots only.")
            return redirect('time', sport=sport_type)

        price_per_hour = 500
        total_amount = total_slots * price_per_hour

        request.session['pending_booking'] = {
            'sport_type': sport_type,
            'name': name,
            'phone': phone,
            'email': email,
            'booking_type': booking_type,
            'selected_slots': selected_slots,
            'total_amount': total_amount,
        }

        return render(request, 'payment.html', {
            'sport_type': sport_type,
            'selected_slots': selected_slots,
            'total_amount': total_amount,
            'name': name
        })

    return redirect('games')

def confirm_payment_view(request):
    booking = request.session.get('pending_booking')

    if not booking:
        messages.error(request, "No booking data found. Please try again.")
        return redirect('games')

    sport_type = booking['sport_type']
    name = booking['name']
    phone = booking['phone']
    email = booking['email']
    booking_type = booking['booking_type']
    selected_slots = booking['selected_slots']

    for key, slots in selected_slots.items():
        date_str = key.split('_', 1)[1]
        booking_date = datetime.strptime(date_str, "%Y-%m-%d").date()

        for slot in slots:
            start_str, end_str = slot.split('-')
            start_time = datetime.strptime(start_str.strip(), "%H:%M").time()
            end_time = datetime.strptime(end_str.strip(), "%H:%M").time()

            
            if Si.objects.filter(date=booking_date, start_time=start_time, end_time=end_time, sport_type=sport_type).exists():
                continue

            Si.objects.create(
                user=request.user,
                name=name,
                phone=phone,
                email=email,
                sport_type=sport_type,
                date=booking_date,
                start_time=start_time,
                end_time=end_time,
                booking_type=booking_type,
                location="Turf A",
                status="Confirmed",
                price_per_hour=500
            )

    del request.session['pending_booking']
    messages.success(request, "Payment successful! Booking confirmed.")
    return redirect('mybook')


def mybook_view(request):
    user_bookings = Si.objects.filter(user=request.user).order_by('-date', 'start_time')
    return render(request, 'mybook.html', {'user_bookings': user_bookings})


def update_view(request, id):
    booking = get_object_or_404(Si, id=id, user=request.user)
    if request.method == 'POST':
        form = BookingForm(request.POST, instance=booking)
        if form.is_valid():
            updated = form.save(commit=False)
            conflict = Si.objects.filter(
                sport_type=updated.sport_type,
                date=updated.date,
                start_time=updated.start_time
            ).exclude(id=booking.id).exists()

            if conflict:
                messages.error(request, "Selected time conflicts with another booking.")
            else:
                updated.full_clean()
                updated.save()
                messages.success(request, "Booking updated successfully.")
                return redirect('mybook')
    else:
        form = BookingForm(instance=booking)

    return render(request, 'update.html', {'form': form, 'booking': booking})




def login_view(request):
    next_url = request.GET.get('next', 'games')
    if request.method == 'POST':
        username = request.POST.get('username').strip()
        password = request.POST.get('password').strip()
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, f"Welcome back, {username}!")
            return redirect(request.POST.get('next') or next_url)
        messages.error(request, "Invalid username or password.")
    return render(request, 'login.html', {'next': next_url})




def signup_view(request):
    next_url = request.GET.get('next', 'games')
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            u = form.save()
            login(request, u)
            messages.success(request, "Account created successfully.")
            return redirect(request.POST.get('next') or next_url)
    else:
        form = SignupForm()
    return render(request, 'signup.html', {'form': form, 'next': next_url})


def admin_bookings_view(request):
    if not request.user.is_superuser:
        messages.error(request, "Access denied. Only admins can view this page.")
        return redirect('home')

    all_bookings = Si.objects.all().order_by('-date', 'start_time')
    return render(request, 'admin_bookings.html', {'all_bookings': all_bookings})



def delete_view(request, id):
    if not request.user.is_superuser:
        messages.error(request, "Access denied. Only admins can delete bookings.")
        return redirect('home')

    booking = get_object_or_404(Si, id=id)
    if request.method == 'POST':
        booking.delete()
        messages.success(request, "Booking deleted successfully.")
        return redirect('admin_bookings')

    return render(request, 'admin_confirm_delete.html', {'booking': booking})


def Tournament_view(request):
    return render(request, 'Tournament.html')

def rules_view(request):
    return render(request, 'rules.html')

def turf_view(request):
    return render(request, 'turf.html')

def fun_view(request):
    return render(request, 'fun.html')

def play_view(request):
    return render(request, 'play.html')

def location_view(request):
    return render(request,'location.html')
