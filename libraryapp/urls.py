from django.urls import path

from .import views
urlpatterns = [
    path('',views.home,name='home'),
    path('log',views.log,name='log'),
    path('abt',views.abt,name='abt'),
    path('signup',views.signup,name='signup'),
    path('loginuserpage',views.loginuserpage,name='loginuserpage'),
    path('adduser',views.adduser,name='adduser'),
    path('adminhome',views.adminhome,name='adminhome'),
    path('userhome',views.userhome,name="userhome"),
    path('pending_users', views.pending_users, name='pending_users'),
    path('approving/<int:user_id>',views.approving,name='approving'),
    path('disapprove_user/<int:user_id>', views.disapprove_user, name='disapprove_user'),
    path('logout',views.logout,name='logout'),
    
    path('addproduct',views.addproduct,name='addproduct'),
    path('managebook',views.managebook,name='managebook'),
    path('editbook/<int:pk>',views.editbook,name="editbook"),
    path('updatebook/<int:pk>',views.updatebook,name="updatebook"),
    path('addcategory',views.addcategory,name="addcategory"),
    path('product',views.product,name="product"),
    path('showuser',views.showuser,name='showuser'),
    path('deleteuser/<int:pk>',views.deleteuser,name='deleteuser'),
    path('category',views.category,name='category'),
    path('userhome',views.userhome,name='userhome'),
    path('allcategory',views.allcategory,name='allcategory'),
    path('categorypage/<str:c_name>/', views.categorypage, name='categorypage'),
    
    path('cartpage', views.cartpage, name='cartpage'),
    path('removefromcart/<int:pk>',views.removefromcart,name='removefromcart'),
    path('checkout', views.checkout, name='checkout'),
    path('addtocart/<int:pk>',views.addtocart,name='addtocart'),
    path('resetpassword',views.resetpassword,name='resetpassword'),
    path('updatepassword',views.updatepassword,name='updatepassword'),
    #purchase history
    path('view_users_history/',views.view_users_history, name='view_users_history'),
    path('book_list',views.book_list,name='book_list'),

    #hhhhhh
    path('search/', views.book_search_view, name='book_search'),
    path('book/<int:book_id>/', views.book_detail_view, name='book_detail'),
    path('viewprofile',views.viewprofile,name='viewprofile'),
    path('rent/<int:book_id>/', views.rent_book, name='rent_book'),
    path('rental-history/', views.rental_history, name='rental_history'),
    path('issue-fine/<int:rental_id>/', views.issue_fine, name='issue_fine'),
    path('return-book/<int:rental_id>/', views.return_book, name='return_book'),
    path('pay-fine/<int:rental_id>/', views.pay_fine, name='pay_fine'),
    path('user/<int:user_id>/rental-history/', views.user_rental_history, name='user_rental_history'),
    path('purchase-history/', views.purchase_history, name='purchase_history'),
    path('user-purchase-history/<int:user_id>/', views.user_purchase_history, name='user_purchase_history'),
    path('editprofile/',views.editprofile,name="editprofile"),
    path('edituser/<int:teacher_id>',views.edituser,name="edituser"),
    path('checkout3/',views.checkout3,name="checkout3"),
    path('send-reminder/<int:rental_id>/', views.send_reminder, name='send_reminder'),
    #damage reprt
    
    path('report_damage_or_loss/<int:rental_id>/', views.report_damage_or_loss, name='report_damage_or_loss'),
    path('pay_fine/<int:rental_id>/', views.pay_fine, name='pay_fine'),
    path('apply_damage_fine/<int:rental_id>/', views.apply_damage_fine, name='apply_damage_fine'),
    
    # path('allrental/',views.allrental,name="allrental"),
    

    path('all_rentals_view/',views.all_rentals_view,name="all_rentals_view"),
    # path('rental_history_view/',views.rental_history_view,name="rental_history_view"),
    path('notify-user/<int:user_id>/', views.notify_user_view, name='send_message_to_user'),




]