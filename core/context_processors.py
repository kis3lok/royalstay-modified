def menu_context(request):
    """
    Контекстный процессор для передачи данных меню во все шаблоны
    """
    context = {
        'site_name': 'RoyalStay - Элитная аренда жилья',
        'current_year': 2025,
        'menu_items': [
            {'name': 'Главная', 'url': 'home', 'icon': 'bi-house'},
            {'name': 'Квартиры', 'url': 'apartment_list', 'icon': 'bi-search'},
            {'name': 'О нас', 'url': 'about', 'icon': 'bi-info-circle'},
            {'name': 'Контакты', 'url': 'contact', 'icon': 'bi-telephone'},
        ]
    }
    
    if request.user.is_authenticated:
        context['user_menu_items'] = [
            {'name': 'Личный кабинет', 'url': 'profile_detail', 'icon': 'bi-person'},
            {'name': 'Выйти', 'url': 'logout', 'icon': 'bi-box-arrow-right'},
        ]
    else:
        context['user_menu_items'] = [
            {'name': 'Вход', 'url': 'login', 'icon': 'bi-box-arrow-in-right'},
            {'name': 'Регистрация', 'url': 'register', 'icon': 'bi-person-plus'},
        ]
    
    if request.user.is_authenticated and request.user.is_staff:
        context['staff_menu_items'] = [
            {'name': 'Админка', 'url': 'admin:index', 'icon': 'bi-gear'},
        ]
    
    return context