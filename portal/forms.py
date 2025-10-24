from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from .models import CharacterSheet, EventReport


class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Электронная почта")

    class Meta:
        model = get_user_model()
        fields = ("username", "email", "password1", "password2")
        labels = {
            "username": "Имя пользователя",
        }


class CharacterSheetForm(forms.ModelForm):
    class Meta:
        model = CharacterSheet
        exclude = ("user", "status",)
        widgets = {
            "professions": forms.Textarea(attrs={"rows": 3}),
            "allies_and_pets": forms.Textarea(attrs={"rows": 3}),
            "property_description": forms.Textarea(attrs={"rows": 3}),
            "skills": forms.Textarea(attrs={"rows": 3}),
            "languages": forms.Textarea(attrs={"rows": 3}),
            "titles": forms.Textarea(attrs={"rows": 3}),
            "religion": forms.Textarea(attrs={"rows": 3}),
            "equipment": forms.Textarea(attrs={"rows": 3}),
            "appearance": forms.Textarea(attrs={"rows": 6}),
            "personality": forms.Textarea(attrs={"rows": 6}),
            "social_position": forms.Textarea(attrs={"rows": 5}),
            "ownership_details": forms.Textarea(attrs={"rows": 4}),
            "history": forms.Textarea(attrs={"rows": 8}),
            "evaluation_summary": forms.Textarea(attrs={"rows": 4}),
        }
        help_texts = {
            "appearance": "Опишите внешность персонажа по образцу, включив детали из таблицы критериев.",
            "personality": "Расскажите о характере и привычках персонажа.",
            "history": "Добавьте историю персонажа, раскрыв ключевые моменты его жизни.",
        }


class EventReportForm(forms.ModelForm):
    class Meta:
        model = EventReport
        exclude = ("user", "status", "admin_notes")
        widgets = {
            "summary": forms.Textarea(attrs={"rows": 6}),
            "outcome": forms.Textarea(attrs={"rows": 6}),
            "event_date": forms.DateInput(attrs={"type": "date"}),
        }
