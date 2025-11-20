from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth.models import User

class Owner(models.Model):
    """Модель владельца квартиры"""
    name = models.CharField(max_length=150, verbose_name="Имя владельца")
    phone = models.CharField(max_length=20, verbose_name="Телефон")
    experience = models.PositiveIntegerField(
        verbose_name="Опыт сдачи жилья", 
        help_text="Опыт в годах",
        default=0
    )
    description = models.TextField(verbose_name="Информация о владельце")
    photo = models.ImageField(upload_to="owners/", blank=True, null=True, verbose_name="Фотография")
    is_verified = models.BooleanField(default=False, verbose_name="Проверенный владелец")
    rating = models.DecimalField(
        max_digits=3, 
        decimal_places=2, 
        default=5.0, 
        verbose_name="Рейтинг",
        validators=[MinValueValidator(0.0), MaxValueValidator(5.0)]
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата регистрации")

    class Meta:
        verbose_name = "Владелец"
        verbose_name_plural = "Владельцы"
        ordering = ['-rating']

    def __str__(self):
        return self.name

    def update_rating(self):
        """Автоматическое обновление рейтинга на основе отзывов"""
        reviews = Review.objects.filter(
            apartment__owner=self,
            is_published=True
        )
        if reviews.exists():
            avg_rating = reviews.aggregate(models.Avg('rating'))['rating__avg']
            self.rating = round(avg_rating, 2)
            self.save()


class Apartment(models.Model):
    """Модель квартиры"""
    SMOKING_CHOICES = [
        ('allowed', 'Разрешено'),
        ('not_allowed', 'Запрещено'),
        ('balcony_only', 'Только на балконе'),
    ]
    
    title = models.CharField(max_length=200, verbose_name="Название")
    address = models.CharField(max_length=255, verbose_name="Адрес")
    description = models.TextField(verbose_name="Описание")
    smoking_policy = models.CharField(
        max_length=20, 
        choices=SMOKING_CHOICES, 
        default='not_allowed',
        verbose_name="Курение"
    )
    max_guests = models.PositiveIntegerField(
        verbose_name="Максимум гостей",
        validators=[MinValueValidator(1)]
    )
    price_per_night = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        verbose_name="Цена за сутки"
    )
    deposit = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        verbose_name="Залог",
        default=0.00
    )
    owner = models.ForeignKey(
        Owner, 
        on_delete=models.CASCADE, 
        related_name='apartments',
        verbose_name="Владелец"
    )
    is_available = models.BooleanField(default=True, verbose_name="Доступна для аренды")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата добавления")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    
    
    area = models.PositiveIntegerField(verbose_name="Площадь (м²)", default=30)
    bedrooms = models.PositiveIntegerField(verbose_name="Спальни", default=1)
    bathrooms = models.PositiveIntegerField(verbose_name="Ванные комнаты", default=1)
    has_wifi = models.BooleanField(default=True, verbose_name="Wi-Fi")
    has_tv = models.BooleanField(default=True, verbose_name="Телевизор")
    has_kitchen = models.BooleanField(default=True, verbose_name="Кухня")
    has_parking = models.BooleanField(default=False, verbose_name="Парковка")
    has_air_cond = models.BooleanField(default=False, verbose_name="Кондиционер")
    
    
    main_image = models.ImageField(
        upload_to="apartments/main/", 
        verbose_name="Главное фото"
    )
    image_2 = models.ImageField(
        upload_to="apartments/", 
        blank=True, null=True,
        verbose_name="Фото 2"
    )
    image_3 = models.ImageField(
        upload_to="apartments/", 
        blank=True, null=True,
        verbose_name="Фото 3"
    )
    image_4 = models.ImageField(
        upload_to="apartments/", 
        blank=True, null=True,
        verbose_name="Фото 4"
    )

    class Meta:
        verbose_name = "Квартира"
        verbose_name_plural = "Квартиры"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.address}"

    def get_total_price(self, nights):
        """Рассчитать общую стоимость"""
        return self.price_per_night * nights + self.deposit

    def get_first_image(self):
        """Получить первое доступное изображение"""
        if self.main_image:
            return self.main_image
        return None


class Review(models.Model):
    """Модель отзыва о квартире/владельце"""
    RATING_CHOICES = [
        (1, '⭐'),
        (2, '⭐⭐'),
        (3, '⭐⭐⭐'),
        (4, '⭐⭐⭐⭐'),
        (5, '⭐⭐⭐⭐⭐'),
    ]
    
    apartment = models.ForeignKey(
        Apartment,
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name="Квартира"
    )
    author_name = models.CharField(max_length=100, verbose_name="Имя автора")
    rating = models.PositiveSmallIntegerField(
        choices=RATING_CHOICES,
        verbose_name="Оценка",
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    text = models.TextField(verbose_name="Текст отзыва")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    is_published = models.BooleanField(default=False, verbose_name="Опубликован")
    
    
    stay_date = models.DateField(verbose_name="Дата проживания")
    nights_stayed = models.PositiveIntegerField(verbose_name="Ночей прожито", default=1)
    
   
    AI_CHOICES = [
        ("ai_checked_true", "Проверено ИИ"),
        ("ai_cancelled", "Отменено ИИ"),
        ("ai_checked_in_progress", "В процессе проверки"),
        ("ai_checked_false", "Не проверено"),
    ]
    
    ai_checked_status = models.CharField(
        max_length=30,
        choices=AI_CHOICES,
        default="ai_checked_false",
        verbose_name="Статус ИИ",
    )

    class Meta:
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"
        ordering = ['-created_at']
        unique_together = ['apartment', 'author_name', 'stay_date']

    def __str__(self):
        return f"Отзыв от {self.author_name} на {self.apartment.title}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        
        if self.is_published:
            self.apartment.owner.update_rating()


class Booking(models.Model):
    """Модель заказа/бронирования"""
    STATUS_CHOICES = [
        ('pending', 'Ожидает подтверждения'),
        ('confirmed', 'Подтверждено'),
        ('completed', 'Завершено'),
        ('cancelled', 'Отменено'),
        ('rejected', 'Отклонено'),
    ]
    
    user = models.ForeignKey(
    User,
    on_delete=models.CASCADE,
    related_name='bookings',
    verbose_name="Пользователь",
    null=True,
    blank=True
)

    apartment = models.ForeignKey(
        Apartment,
        on_delete=models.CASCADE,
        related_name='bookings',
        verbose_name="Квартира"
    )
    client_name = models.CharField(max_length=100, verbose_name="Имя клиента")
    client_phone = models.CharField(max_length=20, verbose_name="Телефон клиента")
    check_in_date = models.DateField(verbose_name="Дата заезда")
    check_out_date = models.DateField(verbose_name="Дата выезда")
    nights = models.PositiveIntegerField(verbose_name="Количество ночей", editable=False)
    total_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name="Общая стоимость",
        editable=False
    )
    guests = models.PositiveIntegerField(
        verbose_name="Количество гостей",
        validators=[MinValueValidator(1)]
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name="Статус"
    )
    special_requests = models.TextField(
        blank=True,
        verbose_name="Особые пожелания"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    
    
    client_email = models.EmailField(verbose_name="Email клиента", blank=True)
    emergency_contact = models.CharField(
        max_length=100,
        verbose_name="Контакт для экстренной связи",
        blank=True
    )

    class Meta:
        verbose_name = "Бронирование"
        verbose_name_plural = "Бронирования"
        ordering = ['-created_at']

    def __str__(self):
        return f"Бронь #{self.id} - {self.client_name}"

    def save(self, *args, **kwargs):
        
        if self.check_in_date and self.check_out_date:
            self.nights = (self.check_out_date - self.check_in_date).days
            if self.nights > 0:  
                self.total_price = self.apartment.get_total_price(self.nights)
            else:
                self.total_price = 0
        super().save(*args, **kwargs)

    def is_available(self):
        """Проверить, доступна ли квартира на эти даты"""
    
        if not self.check_in_date or not self.check_out_date:
            return False
        
    
        if self.check_in_date >= self.check_out_date:
            return False
        
        
        conflicting_bookings = Booking.objects.filter(
            apartment=self.apartment
        ).exclude(
            status__in=['cancelled', 'rejected']
        ).filter(
            check_in_date__lt=self.check_out_date,
            check_out_date__gt=self.check_in_date
        ).exclude(id=self.id if self.id else None)
    
        return not conflicting_bookings.exists()

    def clean(self):
        """Валидация данных бронирования"""
        from django.core.exceptions import ValidationError
        
        if self.check_in_date and self.check_out_date:
            if self.check_in_date >= self.check_out_date:
                raise ValidationError("Дата выезда должна быть после даты заезда")
            
           
            nights = (self.check_out_date - self.check_in_date).days
            if nights < 1:
                raise ValidationError("Минимальное количество ночей - 1")
                
        if self.guests and hasattr(self, 'apartment') and self.apartment:
            if self.guests > self.apartment.max_guests:
                raise ValidationError(
                    f"Максимальное количество гостей для этой квартиры: {self.apartment.max_guests}"
                )