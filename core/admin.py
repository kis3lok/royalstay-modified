from django.contrib import admin
from .models import Apartment, Booking, Review, Owner

@admin.register(Owner)
class OwnerAdmin(admin.ModelAdmin):
    list_display = ['name', 'phone', 'experience', 'rating', 'is_verified']
    list_filter = ['is_verified', 'experience']
    search_fields = ['name', 'phone']
    list_editable = ['is_verified']

@admin.register(Apartment)
class ApartmentAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'address', 'price_per_night', 'max_guests', 
        'is_available', 'owner'
    ]
    list_filter = ['is_available', 'smoking_policy', 'has_wifi', 'has_parking']
    search_fields = ['title', 'address', 'owner__name']
    list_editable = ['is_available', 'price_per_night']
    filter_horizontal = []

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'client_name', 'apartment', 'check_in_date', 
        'check_out_date', 'status', 'total_price'
    ]
    list_filter = ['status', 'check_in_date']
    search_fields = ['client_name', 'client_phone', 'apartment__title']
    list_editable = ['status']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['author_name', 'apartment', 'rating', 'stay_date', 'is_published']
    list_filter = ['rating', 'is_published', 'stay_date']
    search_fields = ['author_name', 'apartment__title']
    list_editable = ['is_published']
    readonly_fields = ['created_at']