from django.urls import path
from . import views

urlpatterns = [

    path('', views.home, name='home'),

    path('login/', views.login_view, name='login'),

    path('register/', views.register, name='register'),

    path('dashboard/', views.dashboard, name='dashboard'),
    path('add-product/', views.add_product, name='add_product'),
    path('view-products/', views.view_products, name='view_products'),
    path('products/', views.explore_products, name='explore_products'),
    path('profile/', views.farmer_profile, name='farmer_profile'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),
    path('change-password/', views.change_password, name='change_password'),

    path('messages/', views.farmers_list, name='farmers_list'),
    path('chat/<int:other_farmer_id>/', views.chat, name='chat'),

    path('logout/', views.logout_view, name='logout'),

    path('admin-login/', views.admin_login, name='admin_login'),

    path('admin-dashboard/',
         views.admin_dashboard,
         name='admin_dashboard'),

    path('admin-logout/',
         views.admin_logout,
         name='admin_logout'),

    path('admin-farmers/', views.admin_farmers, name='admin_farmers'),
    path('about/', views.about, name='about'),

    path('purchase/<int:product_id>/', views.purchase, name='purchase'),
    path('purchase-success/', views.purchase_success, name='purchase_success'),
    path('admin-products/', views.admin_products, name='admin_products'),
    path('admin-purchases/', views.admin_purchases, name='admin_purchases'),
    path('farmer-purchase-history/', views.farmer_purchase_history, name='farmer_purchase_history'),

    # Admin Farm Supplies URLs
    path('admin-farm-supplies/', views.admin_farm_supplies, name='admin_farm_supplies'),
    path('admin-add-supply/<str:item_type>/', views.admin_add_supply, name='admin_add_supply'),
    path('admin-edit-supply/<str:item_type>/<int:item_id>/', views.admin_edit_supply, name='admin_edit_supply'),
    path('admin-delete-supply/<str:item_type>/<int:item_id>/', views.admin_delete_supply, name='admin_delete_supply'),
    path('admin-farm-supply-history/', views.admin_farm_supply_history, name='admin_farm_supply_history'),

    # Farmer Farm Supplies URLs
    path('farm-supplies/', views.farm_supplies_list, name='farm_supplies_list'),
    path('buy-farm-supply/<str:item_type>/<int:item_id>/', views.buy_farm_supply, name='buy_farm_supply'),
    path('farm-supply-purchase-success/', views.farm_supply_purchase_success, name='farm_supply_purchase_success'),
    path('farmer-farm-supply-history/', views.farmer_farm_supply_history, name='farmer_farm_supply_history'),
]