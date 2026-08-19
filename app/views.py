import random
import logging
from datetime import timedelta

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.mail import send_mail
from django.db.models import Q
from django.utils import timezone
from django.contrib.auth.hashers import make_password, check_password

from .models import Products, Usermodel
from .utils import generate_confirm_code

logger = logging.getLogger(__name__)

def index(request):
    products = Products.objects.all()[:4]
    return render(request, 'app/index.html', {'products': products})

def mahsulotlar(request):
    query = request.GET.get('q', '').strip()
    sort = request.GET.get('sort', 'yangiroq')
    products = Products.objects.all()
    if query:
        products = products.filter(Q(name__icontains=query) | Q(category__icontains=query))
    if sort == 'arzonroq':
        products = products.order_by('price')
    elif sort == 'qimmatroq':
        products = products.order_by('-price')
    elif sort == 'yangiroq':
        products = products.order_by('-created_at')
    return render(request, 'app/mahsulotlar.html', {'products': products, 'query': query, 'sort': sort})

def blog(request):
    return render(request, 'app/blog.html')

def biz_haqimizda(request):
    return render(request, 'app/biz-haqimizda.html')

def aloqa(request):
    return render(request, 'app/aloqa.html')

def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        try:
            user = Usermodel.objects.get(email=email)
            if not check_password(password, user.password):
                raise Usermodel.DoesNotExist
            code = generate_confirm_code()
            user.email_confirm_code = code
            user.email_confirm_code_expires = timezone.now() + timedelta(minutes=10)
            user.save()
            try:
                send_mail(
                    'Tasdiqlash kodi',
                    f'Sizning tasdiqlash kodingiz: {code}',
                    'sendersender227@gmail.com',
                    [user.email],
                    fail_silently=False,
                )
            except Exception as e:
                print(f"Email yuborishda xatolik: {e}")
            request.session['pending_user_id'] = user.id
            request.session['post_confirm_redirect'] = 'index'
            messages.success(request, f'Tasdiqlash kodi {user.email} manziliga yuborildi.')
            return redirect('confirm-password')
        except Usermodel.DoesNotExist:
            messages.error(request, 'Email yoki parol noto\'g\'ri.')
    return render(request, 'app/login.html')

def register(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')

        if not name or not email or not password or not password2:
            messages.error(request, 'Barcha maydonlarni to\'ldiring.')
        elif password != password2:
            messages.error(request, 'Parollar bir-biriga mos kelmadi.')
        else:
            user = Usermodel.objects.create(name=name, email=email, password=make_password(password))
            code = generate_confirm_code()
            user.email_confirm_code = code
            user.email_confirm_code_expires = timezone.now() + timedelta(minutes=10)
            user.save()
            try:
                send_mail(
                    'Tasdiqlash kodi',
                    f'Sizning tasdiqlash kodingiz: {code}',
                    'sendersender227@gmail.com',
                    [user.email],
                    fail_silently=False,
                )
            except Exception as e:
                print(f"Email yuborishda xatolik: {e}")
            request.session['pending_user_id'] = user.id
            request.session['post_confirm_redirect'] = 'login'
            messages.success(request, f'Ro\'yxatdan muvaffaqiyatli o\'tdingiz! Tasdiqlash kodi {user.email} manziliga yuborildi.')
            return redirect('confirm-password')
    return render(request, 'app/register.html')

def logout_view(request):
    request.session.flush()
    messages.success(request, 'Tizimdan chiqdingiz.')
    return redirect('login')

def savatcha(request):
    return render(request, 'app/savatcha.html')

def checkout(request):
    return render(request, 'app/checkout.html')

def mahsulot_detail(request, slug):
    product = get_object_or_404(Products, slug=slug)
    related_products = Products.objects.exclude(id=product.id)[:2]
    return render(request, 'app/mahsulot-detail.html', {
        'product': product,
        'related_products': related_products
    })

def blog_detail(request, slug):
    return render(request, 'app/blog-detail.html')

def forgot_password(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        if not email:
            messages.error(request, 'Email manzilini kiriting.')
            return redirect('forgot-password')
        try:
            user = Usermodel.objects.get(email=email)
            code = generate_confirm_code()
            user.email_confirm_code = code
            user.email_confirm_code_expires = timezone.now() + timedelta(minutes=10)
            user.save()
            try:
                send_mail(
                    'Parolni tiklash kodi',
                    f'Parolni tiklash uchun kod: {code}',
                    'sendersender227@gmail.com',
                    [user.email],
                    fail_silently=False,
                )
            except Exception as e:
                logger.error(f"Email yuborishda xatolik: {e}")
                messages.error(request, f'Email yuborishda xatolik: {e}. Iltimos, keyinroq urinib ko\'ring yoki administrator bilan bog\'laning.')
                return redirect('forgot-password')
            request.session['pending_user_id'] = user.id
            request.session['post_confirm_redirect'] = 'reset-password'
            messages.success(request, f'Tiklash kodi {user.email} manziliga yuborildi.')
            return redirect('confirm-password')
        except Usermodel.DoesNotExist:
            messages.error(request, 'Bu email bilan foydalanuvchi topilmadi.')
    return render(request, 'app/forgot-password.html')

def reset_password(request):
    reset_user_id = request.session.get('reset_password_user_id')
    if not reset_user_id:
        messages.error(request, 'Avval email orqali kodni tasdiqlang.')
        return redirect('forgot-password')

    if request.method == 'POST':
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        if not password or not password2:
            messages.error(request, 'Barcha maydonlarni to\'ldiring.')
        elif password != password2:
            messages.error(request, 'Parollar bir-biriga mos kelmadi.')
        else:
            try:
                user = Usermodel.objects.get(id=reset_user_id)
                user.password = make_password(password)
                user.email_confirm_code = None
                user.email_confirm_code_expires = None
                user.save()
                request.session.pop('reset_password_user_id', None)
                request.session.pop('pending_user_id', None)
                messages.success(request, 'Parol muvaffaqiyatli o\'zgartirildi! Endi tizimga kiring.')
                return redirect('login')
            except Usermodel.DoesNotExist:
                messages.error(request, 'Foydalanuvchi topilmadi.')
                return redirect('forgot-password')
    return render(request, 'app/reset-password.html')

def confirm_password(request):
    context = {}
    pending_user_id = request.session.get('pending_user_id')
    if pending_user_id:
        try:
            user = Usermodel.objects.get(id=pending_user_id)
            context['user_email'] = user.email
        except Usermodel.DoesNotExist:
            pass

    if request.method == 'POST':
        code = request.POST.get('code')
        if not pending_user_id:
            messages.error(request, 'Avval tizimga kirish uchun kod oling.')
            return redirect('login')
        try:
            user = Usermodel.objects.get(id=pending_user_id)
            if user.email_confirm_code != code or user.email_confirm_code_expires < timezone.now():
                messages.error(request, 'Kod noto\'g\'ri yoki muddati o\'tgan.')
                return redirect('confirm-password')
            redirect_target = request.session.pop('post_confirm_redirect', 'index')
            if redirect_target == 'reset-password':
                request.session['reset_password_user_id'] = user.id
                request.session.pop('pending_user_id', None)
                user.email_confirm_code = None
                user.email_confirm_code_expires = None
                user.save()
                messages.success(request, 'Kod tasdiqlandi! Endi yangi parol o\'rnating.')
                return redirect('reset-password')
            else:
                request.session['user_id'] = user.id
                request.session['user_name'] = user.name
                request.session.pop('pending_user_id', None)
                user.email_confirm_code = None
                user.email_confirm_code_expires = None
                user.save()
                messages.success(request, 'Hisobingiz muvaffaqiyatli tasdiqlandi!')
                return redirect(redirect_target)
        except Usermodel.DoesNotExist:
            messages.error(request, 'Foydalanuvchi topilmadi.')
            return redirect('login')
    return render(request, 'app/confirm-password.html', context)

def resend_code(request):
    pending_user_id = request.session.get('pending_user_id')
    reset_user_id = request.session.get('reset_password_user_id')
    target_user_id = pending_user_id or reset_user_id
    if not target_user_id:
        messages.error(request, 'Avval email orqali kod oling.')
        return redirect('forgot-password' if not pending_user_id else 'login')
    if reset_user_id and not pending_user_id:
        messages.error(request, 'Parolni tiklash uchun kodni qayta yuborish mumkin emas. Iltimos, parolni tiklashni qaytadan boshlang.')
        return redirect('forgot-password')
    try:
        user = Usermodel.objects.get(id=target_user_id)
        code = generate_confirm_code()
        user.email_confirm_code = code
        user.email_confirm_code_expires = timezone.now() + timedelta(minutes=10)
        user.save()
        try:
            send_mail(
                'Tasdiqlash kodi',
                f'Sizning tasdiqlash kodingiz: {code}',
                'sendersender227@gmail.com',
                [user.email],
                fail_silently=False,
            )
        except Exception as e:
            logger.error(f"Kodni qayta yuborishda xatolik: {e}")
            messages.error(request, f'Kodni qayta yuborishda xatolik: {e}')
            return redirect('confirm-password')
        messages.success(request, 'Kod qayta yuborildi.')
    except Usermodel.DoesNotExist:
        messages.error(request, 'Foydalanuvchi topilmadi.')
    return redirect('confirm-password')

