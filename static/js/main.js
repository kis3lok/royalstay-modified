document.addEventListener('DOMContentLoaded', function() {
    // Инициализация tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    const tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Плавная прокрутка для anchor ссылок
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });

    // Обработка форм с датами
    const today = new Date().toISOString().split('T')[0];
    document.querySelectorAll('input[type="date"]').forEach(input => {
        if (!input.value) {
            input.value = today;
        }
        
        input.addEventListener('change', function() {
            validateDates(this);
        });
    });

    // Валидация дат
    function validateDates(dateInput) {
        const form = dateInput.closest('form');
        const checkIn = form.querySelector('input[name="check_in"]');
        const checkOut = form.querySelector('input[name="check_out"]');
        
        if (checkIn && checkOut && checkIn.value && checkOut.value) {
            if (new Date(checkIn.value) >= new Date(checkOut.value)) {
                showToast('Дата выезда должна быть после даты заезда', 'error');
                checkOut.value = '';
            }
        }
    }

    // Показ уведомлений
    function showToast(message, type = 'info') {
        const toast = document.createElement('div');
        toast.className = `toast align-items-center text-white bg-${type === 'error' ? 'danger' : 'success'} border-0`;
        toast.setAttribute('role', 'alert');
        toast.setAttribute('aria-live', 'assertive');
        toast.setAttribute('aria-atomic', 'true');
        
        toast.innerHTML = `
            <div class="d-flex">
                <div class="toast-body">${message}</div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
            </div>
        `;
        
        document.body.appendChild(toast);
        const bsToast = new bootstrap.Toast(toast);
        bsToast.show();
        
        toast.addEventListener('hidden.bs.toast', function () {
            document.body.removeChild(toast);
        });
    }

    // Ленивая загрузка изображений
    if ('IntersectionObserver' in window) {
        const lazyImages = document.querySelectorAll('img[data-src]');
        
        const imageObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    img.src = img.dataset.src;
                    img.classList.remove('lazy');
                    imageObserver.unobserve(img);
                }
            });
        });

        lazyImages.forEach(img => {
            imageObserver.observe(img);
        });
    }

    // Обработка бронирования
    const bookingForms = document.querySelectorAll('form[data-booking-form]');
    bookingForms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const checkIn = form.querySelector('input[name="check_in"]');
            const checkOut = form.querySelector('input[name="check_out"]');
            
            if (checkIn && checkOut) {
                const nights = Math.ceil((new Date(checkOut.value) - new Date(checkIn.value)) / (1000 * 60 * 60 * 24));
                if (nights < 1) {
                    e.preventDefault();
                    showToast('Минимальное бронирование - 1 ночь', 'error');
                }
            }
        });
    });

    // Анимация счетчиков
    function animateCounter(element, target, duration) {
        const start = 0;
        const increment = target / (duration / 16);
        let current = start;
        
        const timer = setInterval(() => {
            current += increment;
            if (current >= target) {
                element.textContent = Math.round(target);
                clearInterval(timer);
            } else {
                element.textContent = Math.round(current);
            }
        }, 16);
    }

    // Запуск анимации при скролле
    const counters = document.querySelectorAll('.counter');
    let animated = false;
    
    function checkCounters() {
        if (!animated && window.scrollY > document.querySelector('.counters-section').offsetTop - window.innerHeight + 200) {
            counters.forEach(counter => {
                animateCounter(counter, parseInt(counter.dataset.target), 2000);
            });
            animated = true;
        }
    }
    
    if (document.querySelector('.counters-section')) {
        window.addEventListener('scroll', checkCounters);
        checkCounters(); // Проверить при загрузке
    }

    // Темная тема по умолчанию
    if (!localStorage.getItem('theme')) {
        localStorage.setItem('theme', 'dark');
    }

    // Инициализация каруселей
    const carousels = document.querySelectorAll('.carousel');
    carousels.forEach(carousel => {
        new bootstrap.Carousel(carousel, {
            interval: 5000,
            wrap: true
        });
    });
});

// Дополнительные функции
function formatPrice(price) {
    return new Intl.NumberFormat('ru-RU').format(price) + ' ₽';
}

function calculateTotal(nights, pricePerNight, deposit = 0) {
    return (nights * pricePerNight) + deposit;
}