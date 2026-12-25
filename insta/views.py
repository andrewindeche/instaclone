from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render
from django.templatetags.static import static

from .forms import UpdateUserForm, UpdateUserProfileForm, UploadPicForm, commentForm
from .models import Follow, Image, Profile

LOGIN_URL = '/accounts/login/'

PROFILE_SAMPLES = [
    ('img/children.jpg', 56, 2),
    ('img/drake.jpg', 89, 5),
    ('img/bmw.png', 42, 1),
    ('img/lt.jpg', 38, 0),
    ('img/car5.jpg', 47, 1),
    ('img/stock3.jpg', 94, 3),
    ('img/kn.jpg', 52, 4),
    ('img/s11.jpg', 66, 2),
    ('img/s10.jpg', 45, 0),
    ('img/car1.jpg', 34, 1),
    ('img/car3.jpeg', 41, 0),
    ('img/lion_stock.jpg', 30, 2),
]

EXPLORE_SAMPLES = [
    ('img/alaska2.jpg', 214, 12),
    ('img/children.jpg', 56, 2),
    ('img/drake.jpg', 89, 5),
    ('img/bmw.png', 42, 1),
    ('img/car.png', 128, 7),
    ('img/car1.jpg', 34, 1),
    ('img/car3.jpeg', 41, 0),
    ('img/car4.jpeg', 63, 3),
    ('img/car5.jpg', 47, 1),
    ('img/lt.jpg', 38, 0),
    ('img/kn.jpg', 52, 4),
    ('img/s10.jpg', 45, 0),
    ('img/s11.jpg', 66, 2),
    ('img/stock3.jpg', 94, 3),
    ('img/stock9.jpeg', 176, 9),
    ('img/lion_stock.jpg', 30, 2),
    ('img/street-wallpaper.jpg', 152, 6),
    ('img/404.jpg', 75, 4),
    ('img/avatar.jpg', 88, 2),
    ('img/profile1.jpeg', 61, 1),
    ('img/sb.jpeg', 49, 3),
    ('img/ja.png', 103, 5),
    ('img/bmk.png', 117, 8),
    ('img/gadgetworld.png', 92, 4),
]


def sample_items(items):
    return [{'image': static(path), 'likes': likes, 'comments': comments} for path, likes, comments in items]


def get_suggestions(user):
    following_ids = Follow.objects.filter(follower=user.profile).values_list('followed_id', flat=True)
    return Profile.objects.select_related('user').exclude(user=user).exclude(id__in=following_ids)[:5]


def get_follow_stats(profile):
    return (
        profile.posts.count(),
        Follow.objects.filter(followed=profile).count(),
        Follow.objects.filter(follower=profile).count(),
    )


def get_posts(profile=None):
    queryset = Image.objects.select_related('user__user').prefetch_related(
        'likes', 'comment_set__name__user'
    )
    if profile is not None:
        queryset = queryset.filter(user=profile)
    return queryset


@login_required(login_url=LOGIN_URL)
def index(request):
    if request.method == 'POST':
        form = UploadPicForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.user = request.user.profile
            post.save()
            return redirect('index')

    following_ids = list(Follow.objects.filter(follower=request.user.profile).values_list('followed_id', flat=True))
    params = {
        'posts': get_posts(),
        'stories': Profile.objects.select_related('user').exclude(user=request.user)[:8],
        'suggestions': get_suggestions(request.user),
        'following_ids': following_ids,
        'upload_form': UploadPicForm(),
        'comment_form': commentForm(),
    }
    return render(request, 'index.html', params)


@login_required(login_url=LOGIN_URL)
def profile(request):
    if request.method == 'POST':
        user_form = UpdateUserForm(request.POST, instance=request.user)
        prof_form = UpdateUserProfileForm(request.POST, request.FILES, instance=request.user.profile)
        if user_form.is_valid() and prof_form.is_valid():
            user_form.save()
            prof_form.save()
            return redirect('profile')
    else:
        user_form = UpdateUserForm(instance=request.user)
        prof_form = UpdateUserProfileForm(instance=request.user.profile)

    profile_obj = request.user.profile
    posts_count, followers_count, following_count = get_follow_stats(profile_obj)
    following_ids = list(Follow.objects.filter(follower=profile_obj).values_list('followed_id', flat=True))
    params = {
        'profile': profile_obj,
        'images': get_posts(profile_obj),
        'posts_count': posts_count,
        'followers_count': followers_count,
        'following_count': following_count,
        'user_form': user_form,
        'prof_form': prof_form,
        'upload_form': UploadPicForm(),
        'comment_form': commentForm(),
        'suggestions': get_suggestions(request.user),
        'following_ids': following_ids,
        'samples': sample_items(PROFILE_SAMPLES),
    }
    return render(request, 'profile.html', params)


@login_required(login_url=LOGIN_URL)
def user_profile(request, username):
    user_prof = get_object_or_404(User, username=username)
    if request.user == user_prof:
        return redirect('profile')

    profile_obj = user_prof.profile
    posts_count, followers_count, following_count = get_follow_stats(profile_obj)
    is_following = Follow.objects.filter(follower=request.user.profile, followed=profile_obj).exists()
    following_ids = list(Follow.objects.filter(follower=request.user.profile).values_list('followed_id', flat=True))
    params = {
        'profile': profile_obj,
        'images': get_posts(profile_obj),
        'posts_count': posts_count,
        'followers_count': followers_count,
        'following_count': following_count,
        'is_following': is_following,
        'suggestions': get_suggestions(request.user),
        'following_ids': following_ids,
    }
    return render(request, 'user_profile.html', params)


@login_required(login_url=LOGIN_URL)
def uploadPic(request):
    if request.method == 'POST':
        form = UploadPicForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.user = request.user.profile
            post.save()
    return redirect('index')


@login_required(login_url=LOGIN_URL)
def comments(request, image_id):
    post = get_object_or_404(Image, pk=image_id)
    if request.method == 'POST':
        form = commentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.name = request.user.profile
            comment.related_post = post
            comment.save()
    return redirect('index')


@login_required(login_url=LOGIN_URL)
def like_post(request, image_id):
    post = get_object_or_404(Image, pk=image_id)
    if request.user in post.likes.all():
        post.likes.remove(request.user)
    else:
        post.likes.add(request.user)
    return redirect('index')


@login_required(login_url=LOGIN_URL)
def explore(request):
    return render(request, 'explore.html', {'samples': sample_items(EXPLORE_SAMPLES)})


@login_required(login_url=LOGIN_URL)
def search_profile(request):
    query = request.GET.get('search_user', '').strip()
    results = Profile.search_profile(query) if query else Profile.objects.none()
    following_ids = list(Follow.objects.filter(follower=request.user.profile).values_list('followed_id', flat=True))
    params = {
        'query': query,
        'results': results,
        'suggestions': get_suggestions(request.user),
        'following_ids': following_ids,
    }
    return render(request, 'search_results.html', params)


@login_required(login_url=LOGIN_URL)
def follow(request, to_follow):
    target = get_object_or_404(Profile, pk=to_follow)
    Follow.objects.get_or_create(follower=request.user.profile, followed=target)
    return redirect('user_profile', username=target.user.username)


@login_required(login_url=LOGIN_URL)
def unfollow(request, to_unfollow):
    target = get_object_or_404(Profile, pk=to_unfollow)
    Follow.objects.filter(follower=request.user.profile, followed=target).delete()
    return redirect('user_profile', username=target.user.username)
