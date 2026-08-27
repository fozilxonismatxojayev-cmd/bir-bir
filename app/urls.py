from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('mahsulotlar/', views.mahsulotlar, name='mahsulotlar'),
    path('blog/', views.blog, name='blog'),
    path('biz-haqimizda/', views.biz_haqimizda, name='biz-haqimizda'),
    path('aloqa/', views.aloqa, name='aloqa'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('savatcha/', views.savatcha, name='savatcha'),
    path('checkout/', views.checkout, name='checkout'),
    path('mahsulot/<slug:slug>/', views.mahsulot_detail, name='mahsulot-detail'),
    path('blog/<slug:slug>/', views.blog_detail, name='blog-detail'),
    path('forgot-password/', views.forgot_password, name='forgot-password'),
    path('reset-password/', views.reset_password, name='reset-password'),
    path('confirm-password/', views.confirm_password, name='confirm-password'),
    path('resend-code/', views.resend_code, name='resend-code'),
    path('admin-dashboard/', views.admin_dashboard, name='admin-dashboard'),
    path('admin-dashboard/add-product/', views.admin_add_product, name='admin-add-product'),
    path('admin-dashboard/edit-product/<int:pk>/', views.admin_edit_product, name='admin-edit-product'),
    path('admin-dashboard/delete-product/<int:pk>/', views.admin_delete_product, name='admin-delete-product'),
]
