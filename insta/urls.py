from . import views
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', views.index, name='index'),
    path('profile/', views.profile, name='profile'),
    path('user_profile/<str:username>/', views.user_profile, name='user_profile'),
    path('upload/', views.uploadPic, name='upload_pic'),
    path('explore/', views.explore, name='explore'),
    path('search/', views.search_profile, name='search'),
    path('comment/<int:image_id>', views.comments, name='comments'),
    path('like/<int:image_id>', views.like_post, name='like'),
    path('follow/<int:to_follow>/', views.follow, name='follow'),
    path('unfollow/<int:to_unfollow>/', views.unfollow, name='unfollow'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
