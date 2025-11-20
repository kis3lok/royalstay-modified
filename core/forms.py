from django import forms
from .models import Booking, Review, Apartment
from django.core.exceptions import ValidationError
from datetime import date

class BookingForm(forms.ModelForm):
    """Форма бронирования квартиры"""
    
    def __init__(self, *args, **kwargs):
        self.apartment = kwargs.pop('apartment', None)
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        if self.user and self.user.is_authenticated:
            self.fields['client_name'].initial = f"{self.user.first_name} {self.user.last_name}".strip() or self.user.username
            self.fields['client_email'].initial = self.user.email
        
        if self.apartment:
            self.fields['guests'].widget.attrs['max'] = self.apartment.max_guests
    
    class Meta:
        model = Booking
        fields = [
            'client_name', 'client_phone', 'client_email',
            'check_in_date', 'check_out_date', 'guests',
            'special_requests', 'emergency_contact'
        ]
        widgets = {
            'check_in_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control',
                'min': str(date.today())
            }),
            'check_out_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control',
                'min': str(date.today())
            }),
            'client_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ваше полное имя'
            }),
            'client_phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+7 (999) 123-45-67'
            }),
            'client_email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'your@email.com'
            }),
            'guests': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1
            }),
            'special_requests': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Особые пожелания...'
            }),
            'emergency_contact': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Контактное лицо на случай экстренной связи'
            }),
        }
        labels = {
            'client_name': 'Ваше имя',
            'client_phone': 'Телефон',
            'client_email': 'Email',
            'check_in_date': 'Дата заезда',
            'check_out_date': 'Дата выезда',
            'guests': 'Количество гостей',
            'special_requests': 'Особые пожелания',
            'emergency_contact': 'Экстренный контакт',
        }

    def clean(self):
        cleaned_data = super().clean()
        check_in = cleaned_data.get('check_in_date')
        check_out = cleaned_data.get('check_out_date')
        guests = cleaned_data.get('guests')

        if check_in and check_out:
            if check_in >= check_out:
                raise ValidationError("Дата выезда должна быть после даты заезда")
            
            if (check_out - check_in).days < 1:
                raise ValidationError("Минимальное бронирование - 1 ночь")

        if self.apartment and guests:
            if guests > self.apartment.max_guests:
                raise ValidationError(
                    f"Максимальное количество гостей: {self.apartment.max_guests}"
                )

        return cleaned_data


class ReviewForm(forms.ModelForm):
    """Форма отзыва"""
    
    class Meta:
        model = Review
        fields = ['author_name', 'rating', 'text', 'stay_date', 'nights_stayed']
        widgets = {
            'author_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ваше имя'
            }),
            'rating': forms.Select(attrs={
                'class': 'form-select'
            }),
            'text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Поделитесь впечатлениями о проживании...'
            }),
            'stay_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control'
            }),
            'nights_stayed': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1
            }),
        }
        labels = {
            'author_name': 'Ваше имя',
            'rating': 'Оценка',
            'text': 'Отзыв',
            'stay_date': 'Дата проживания',
            'nights_stayed': 'Количество ночей',
        }

    def clean(self):
        cleaned_data = super().clean()
        stay_date = cleaned_data.get('stay_date')
        
        if stay_date and stay_date > date.today():
            raise ValidationError("Дата проживания не может быть в будущем")
            
        return cleaned_data


class ApartmentSearchForm(forms.Form):
    """Форма поиска квартир"""
    check_in = forms.DateField(
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control',
            'min': str(date.today())
        }),
        label='Дата заезда',
        required=False
    )
    check_out = forms.DateField(
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control',
            'min': str(date.today())
        }),
        label='Дата выезда',
        required=False
    )
    guests = forms.IntegerField(
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'min': 1,
            'placeholder': 'Количество гостей'
        }),
        label='Гости',
        required=False,
        initial=1
    )
    max_price = forms.DecimalField(
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Максимальная цена'
        }),
        label='Макс. цена за ночь',
        required=False
    )
    smoking = forms.ChoiceField(
        choices=[('', 'Любая')] + Apartment.SMOKING_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Курение',
        required=False
    )
    wifi = forms.BooleanField(
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label='Wi-Fi',
        required=False
    )
    parking = forms.BooleanField(
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label='Парковка',
        required=False
    )
    air_cond = forms.BooleanField(
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label='Кондиционер',
        required=False
    )