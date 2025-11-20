from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView, TemplateView
from django.urls import reverse_lazy
from django.contrib import messages
from django.db.models import Q, Avg
from django.utils import timezone
from datetime import timedelta
from .models import Apartment, Booking, Review, Owner
from .forms import BookingForm, ReviewForm, ApartmentSearchForm

class HomeView(ListView):
    """Главная страница с поиском и featured квартирами"""
    model = Apartment
    template_name = 'home.html'
    context_object_name = 'apartments'
    
    def get_queryset(self):
        return Apartment.objects.filter(is_available=True)[:6]
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_form'] = ApartmentSearchForm(self.request.GET or None)
        return context


class ApartmentListView(ListView):
    """Список всех квартир с фильтрацией"""
    model = Apartment
    template_name = 'apartments/apartment_list.html'
    context_object_name = 'apartments'
    paginate_by = 9
    
    def get_queryset(self):
        queryset = Apartment.objects.filter(is_available=True)
        form = ApartmentSearchForm(self.request.GET)
        
        if form.is_valid():
            check_in = form.cleaned_data.get('check_in')
            check_out = form.cleaned_data.get('check_out')
            guests = form.cleaned_data.get('guests')
            max_price = form.cleaned_data.get('max_price')
            smoking = form.cleaned_data.get('smoking')
            wifi = form.cleaned_data.get('wifi')
            parking = form.cleaned_data.get('parking')
            air_cond = form.cleaned_data.get('air_cond')
            
            
            if check_in and check_out:
                if check_in >= check_out:
                    messages.error(self.request, "Дата выезда должна быть после даты заезда")
                else:
                    
                    conflicting_bookings = Booking.objects.filter(
                        Q(check_in_date__lt=check_out) &
                        Q(check_out_date__gt=check_in) &
                        ~Q(status__in=['cancelled', 'rejected'])
                    ).values_list('apartment_id', flat=True)
                    
                    queryset = queryset.exclude(id__in=conflicting_bookings)
            
            if guests:
                queryset = queryset.filter(max_guests__gte=guests)
            
            if max_price:
                queryset = queryset.filter(price_per_night__lte=max_price)
            
            if smoking:
                queryset = queryset.filter(smoking_policy=smoking)
            
            if wifi:
                queryset = queryset.filter(has_wifi=True)
            
            if parking:
                queryset = queryset.filter(has_parking=True)
            
            if air_cond:
                queryset = queryset.filter(has_air_cond=True)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_form'] = ApartmentSearchForm(self.request.GET)
        return context


class ApartmentDetailView(DetailView):
    """Детальная страница квартиры"""
    model = Apartment
    template_name = 'apartments/apartment_detail.html'
    context_object_name = 'apartment'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['booking_form'] = BookingForm()
        context['reviews'] = self.object.reviews.filter(is_published=True)[:5]
        context['review_form'] = ReviewForm()
        context['similar_apartments'] = Apartment.objects.filter(
            is_available=True
        ).exclude(
            id=self.object.id
        )[:4]
        return context


class BookingCreateView(CreateView):
    """Создание бронирования"""
    model = Booking
    form_class = BookingForm
    template_name = 'booking/create_booking.html'
    
    def get_apartment(self):
        return get_object_or_404(Apartment, id=self.kwargs['apartment_id'])
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['apartment'] = self.get_apartment()
        return kwargs
    
    def form_valid(self, form):
        apartment = self.get_apartment()
        booking = form.save(commit=False)
        booking.apartment = apartment
        
        if self.request.user.is_authenticated:
            booking.user = self.request.user

        
        if not booking.is_available():
            messages.error(
                self.request,
                "К сожалению, квартира уже забронирована на эти даты."
            )
            return self.form_invalid(form)
        
        booking.save()
        messages.success(
            self.request,
            f"Бронирование создано! Общая стоимость: {booking.total_price} руб."
        )
        return redirect('booking_success', pk=booking.id)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['apartment'] = self.get_apartment()
        return context
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['apartment'] = self.get_apartment()
        kwargs['user'] = self.request.user  
        return kwargs


class BookingSuccessView(DetailView):
    """Страница успешного бронирования"""
    model = Booking
    template_name = 'booking/booking_success.html'
    context_object_name = 'booking'


class ReviewCreateView(CreateView):
    """Создание отзыва"""
    model = Review
    form_class = ReviewForm
    template_name = 'reviews/create_review.html'
    
    def get_success_url(self):
        apartment_id = self.kwargs['apartment_id']
        return reverse_lazy('apartment_detail', kwargs={'pk': apartment_id})
    
    def form_valid(self, form):
        apartment_id = self.kwargs['apartment_id']
        apartment = get_object_or_404(Apartment, id=apartment_id)
        
        review = form.save(commit=False)
        review.apartment = apartment
        
        review.is_published = True
        
        review.save()
        
        messages.success(self.request, "Спасибо за ваш отзыв!")
        return redirect(self.get_success_url())
    
    def form_invalid(self, form):
        """Обработка невалидной формы"""
        messages.error(self.request, "Пожалуйста, исправьте ошибки в форме.")
        return super().form_invalid(form)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['apartment'] = get_object_or_404(Apartment, id=self.kwargs['apartment_id'])
        return context

class OwnerDetailView(DetailView):
    """Профиль владельца"""
    model = Owner
    template_name = 'owners/owner_detail.html'
    context_object_name = 'owner'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['apartments'] = self.object.apartments.filter(is_available=True)
        context['reviews'] = Review.objects.filter(
            apartment__owner=self.object,
            is_published=True
        )[:10]
        return context


class AboutView(TemplateView):
    """Страница о компании"""
    template_name = 'about.html'


class ContactView(TemplateView):
    """Страница контактов"""
    template_name = 'contact.html'


def handler404(request, exception):
    """Обработчик 404 ошибки"""
    return render(request, '404.html', status=404)


def handler500(request):
    """Обработчик 500 ошибки"""
    return render(request, '500.html', status=500)