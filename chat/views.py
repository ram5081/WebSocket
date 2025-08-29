# Create your views here.
from django.shortcuts import render
from django.contrib.auth.decorators import login_required

def index(request):
    return render(request, "chat.html")

@login_required
def index(request):
    return render(request, "chat.html", {"username": request.user.username})