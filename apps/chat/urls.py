from django.urls import path
from .views import chat_ask, policy_ask

urlpatterns = [
    path("ask", chat_ask),
    path("policy", policy_ask),
]
