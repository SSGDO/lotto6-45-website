from django.urls import path

from . import views

app_name = 'lotto'

urlpatterns = [
    # 메인
    path('', views.index, name='index'),

    # 회원가입
    path('register/', views.register, name='register'),

    # 사용자 기능
    path('purchase/', views.purchase, name='purchase'),
    path('my-tickets/', views.my_tickets, name='my_tickets'),
    path('check-winning/', views.check_winning, name='check_winning'),

    # 관리자 기능
    path('admin-panel/', views.admin_panel, name='admin_panel'),
    path('admin-panel/sales/', views.admin_sales, name='admin_sales'),
    path('admin-panel/draw/', views.admin_draw, name='admin_draw'),
    path('admin-panel/draw/<int:round_id>/', views.do_draw, name='do_draw'),
    path('admin-panel/winners/', views.admin_winners, name='admin_winners'),
]