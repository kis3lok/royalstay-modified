"""
URL configuration for royalstay project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from core.views import (
    HomeView, 
    ApartmentListView, 
    ApartmentDetailView, 
    BookingCreateView, 
    BookingSuccessView,
    ReviewCreateView,
    OwnerDetailView,
    AboutView,
    ContactView
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', HomeView.as_view(), name='home'),
    path('apartments/', ApartmentListView.as_view(), name='apartment_list'),
    path('apartments/<int:pk>/', ApartmentDetailView.as_view(), name='apartment_detail'),
    path('apartments/<int:apartment_id>/book/', BookingCreateView.as_view(), name='create_booking'),
    path('booking/<int:pk>/success/', BookingSuccessView.as_view(), name='booking_success'),
    path('apartments/<int:apartment_id>/review/', ReviewCreateView.as_view(), name='create_review'),
    path('owners/<int:pk>/', OwnerDetailView.as_view(), name='owner_detail'),
    path('about/', AboutView.as_view(), name='about'),
    path('contact/', ContactView.as_view(), name='contact'),
    path('users/', include('users.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)