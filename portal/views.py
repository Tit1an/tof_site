from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DetailView, FormView, TemplateView, UpdateView

from .forms import CharacterSheetForm, EventReportForm, UserRegistrationForm
from .models import CharacterSheet, EventReport
from .score_reference import SCORE_REFERENCE


class HomePageView(TemplateView):
    template_name = "home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "score_reference": SCORE_REFERENCE,
                "feature_list": [
                    {
                        "title": "Авторская система крафта",
                        "description": "Экономика сервера держится на уникальных чертежах, ингредиентах и репутации мастера. Каждый предмет имеет собственную историю и влияние на игровой процесс.",
                    },
                    {
                        "title": "Авторская система прокачки",
                        "description": "Развивайте персонажа через сюжетные арки, ежедневные активности и кооперацию с другими игроками.",
                    },
                    {
                        "title": "Уникальная боевая система",
                        "description": "Комбинируйте способности, тактики и окружение, чтобы раскрыть потенциал героев во время сюжетных и PvP-сражений.",
                    },
                    {
                        "title": "Живая экономика",
                        "description": "Торговые пути, гильдии, ярмарки и контракты — всё связано в единую сеть, которая реагирует на действия игроков.",
                    },
                ],
            }
        )
        return context


class RegisterView(FormView):
    form_class = UserRegistrationForm
    template_name = "registration/register.html"
    success_url = reverse_lazy("dashboard")

    def form_valid(self, form):
        user = form.save()
        login(self.request, user)
        messages.success(self.request, "Добро пожаловать в Twist of Fate! Ваш аккаунт успешно создан.")
        return super().form_valid(form)


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "characters": self.request.user.character_sheets.all(),
                "events": self.request.user.event_reports.all(),
            }
        )
        return context


class OwnerRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        obj = self.get_object()
        return obj.user == self.request.user or self.request.user.is_staff

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            return HttpResponseForbidden("У вас нет доступа к этой анкете.")
        return super().handle_no_permission()


class CharacterSheetCreateView(LoginRequiredMixin, CreateView):
    form_class = CharacterSheetForm
    model = CharacterSheet
    template_name = "portal/character_form.html"

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Черновик анкеты создан. Не забудьте отправить его на проверку.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("character_detail", kwargs={"pk": self.object.pk})


class CharacterSheetUpdateView(LoginRequiredMixin, OwnerRequiredMixin, UpdateView):
    form_class = CharacterSheetForm
    model = CharacterSheet
    template_name = "portal/character_form.html"

    def get_queryset(self):
        queryset = CharacterSheet.objects.all()
        if not self.request.user.is_staff:
            queryset = queryset.filter(user=self.request.user)
        return queryset

    def dispatch(self, request, *args, **kwargs):
        obj = self.get_object()
        if not obj.is_editable and not request.user.is_staff:
            messages.warning(request, "Анкета уже отправлена на проверку. Изменение недоступно.")
            return redirect("character_detail", pk=obj.pk)
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        messages.success(self.request, "Изменения сохранены.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("character_detail", kwargs={"pk": self.object.pk})


class CharacterSheetDetailView(LoginRequiredMixin, OwnerRequiredMixin, DetailView):
    model = CharacterSheet
    queryset = CharacterSheet.objects.select_related("user")
    template_name = "portal/character_detail.html"
    context_object_name = "character"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["score_reference"] = SCORE_REFERENCE
        return context


@login_required
def submit_character(request, pk):
    character = get_object_or_404(CharacterSheet, pk=pk, user=request.user)
    if character.status == CharacterSheet.CharacterStatus.DRAFT:
        character.status = CharacterSheet.CharacterStatus.SUBMITTED
        character.save(update_fields=["status", "updated_at"])
        messages.success(request, "Анкета отправлена на проверку администрации.")
    else:
        messages.info(request, "Анкета уже отправлена или обработана.")
    return redirect("character_detail", pk=pk)


class EventReportCreateView(LoginRequiredMixin, CreateView):
    form_class = EventReportForm
    model = EventReport
    template_name = "portal/event_form.html"

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Отчет отправлен на рассмотрение.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("event_detail", kwargs={"pk": self.object.pk})


class EventReportDetailView(LoginRequiredMixin, OwnerRequiredMixin, DetailView):
    model = EventReport
    queryset = EventReport.objects.select_related("user")
    template_name = "portal/event_detail.html"
    context_object_name = "event"

    def get_queryset(self):
        queryset = EventReport.objects.all()
        if not self.request.user.is_staff:
            queryset = queryset.filter(user=self.request.user)
        return queryset


class StaffRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            return HttpResponseForbidden("Доступ разрешен только сотрудникам администрации.")
        return super().handle_no_permission()


class EventModerationListView(StaffRequiredMixin, TemplateView):
    template_name = "portal/event_moderation.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["pending_events"] = EventReport.objects.filter(status=EventReport.EventStatus.PENDING)
        context["approved_events"] = EventReport.objects.filter(status=EventReport.EventStatus.APPROVED)[:10]
        context["rejected_events"] = EventReport.objects.filter(status=EventReport.EventStatus.REJECTED)[:10]
        return context


@login_required
def change_event_status(request, pk, status):
    if not request.user.is_staff:
        return HttpResponseForbidden("Только администрация может изменять статус событий.")
    event = get_object_or_404(EventReport, pk=pk)
    if status not in dict(EventReport.EventStatus.choices):
        messages.error(request, "Неизвестный статус.")
    else:
        event.status = status
        event.save(update_fields=["status", "updated_at"])
        messages.success(request, "Статус события обновлен.")
    return redirect("event_moderation")
