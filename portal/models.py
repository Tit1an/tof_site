from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
        ordering = ("-created_at",)


class CharacterSheet(TimeStampedModel):
    class CharacterStatus(models.TextChoices):
        DRAFT = "draft", _("Черновик")
        SUBMITTED = "submitted", _("Отправлено на проверку")
        APPROVED = "approved", _("Одобрено")
        REVISION = "revision", _("Требует доработки")

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="character_sheets")
    title = models.CharField(max_length=255, verbose_name=_("Название анкеты"))
    mechanical_name = models.CharField(max_length=255, verbose_name=_("Игровое имя (механическое)"))
    roleplay_name = models.CharField(max_length=255, verbose_name=_("Ролевое имя"))
    race = models.CharField(max_length=255, verbose_name=_("Раса"))
    nationality = models.CharField(max_length=255, blank=True, verbose_name=_("Народность"))
    gender = models.CharField(max_length=64, verbose_name=_("Пол"))
    age = models.PositiveIntegerField(verbose_name=_("Возраст"))
    character_class = models.CharField(max_length=255, verbose_name=_("Класс"))
    subclasses = models.CharField(max_length=255, blank=True, verbose_name=_("Субклассы"))
    professions = models.TextField(blank=True, verbose_name=_("Профессии"))
    allies_and_pets = models.TextField(blank=True, verbose_name=_("Союзники и питомцы"))
    property_description = models.TextField(blank=True, verbose_name=_("Имущество"))
    guard_npcs = models.CharField(max_length=255, blank=True, verbose_name=_("НПС охранники"))
    worker_npcs = models.CharField(max_length=255, blank=True, verbose_name=_("НПС работники"))
    slaves = models.CharField(max_length=255, blank=True, verbose_name=_("Рабы"))
    skills = models.TextField(blank=True, verbose_name=_("Навыки"))
    languages = models.TextField(blank=True, verbose_name=_("Языки"))
    titles = models.TextField(blank=True, verbose_name=_("Титулы и звания"))
    religion = models.TextField(blank=True, verbose_name=_("Религия"))
    equipment = models.TextField(blank=True, verbose_name=_("Предметы экипировки"))
    requested_currency = models.CharField(max_length=255, blank=True, verbose_name=_("Запрашиваемые монеты"))
    appearance = models.TextField(blank=True, verbose_name=_("Внешность"))
    personality = models.TextField(blank=True, verbose_name=_("Характер"))
    social_position = models.TextField(blank=True, verbose_name=_("Социальная позиция"))
    ownership_details = models.TextField(blank=True, verbose_name=_("Описание владения"))
    history = models.TextField(blank=True, verbose_name=_("История персонажа"))
    evaluation_summary = models.TextField(blank=True, verbose_name=_("Резюме проверки"))
    total_points = models.PositiveIntegerField(default=0, verbose_name=_("Полученные баллы"))
    required_points = models.PositiveIntegerField(default=0, verbose_name=_("Требуемые баллы"))
    rank = models.CharField(max_length=32, blank=True, verbose_name=_("Ранг анкеты"))
    verdict = models.CharField(max_length=255, blank=True, verbose_name=_("Вердикт"))
    status = models.CharField(max_length=16, choices=CharacterStatus.choices, default=CharacterStatus.DRAFT)

    class Meta(TimeStampedModel.Meta):
        verbose_name = _("Анкета персонажа")
        verbose_name_plural = _("Анкеты персонажей")

    def __str__(self) -> str:
        return f"{self.roleplay_name} ({self.user})"

    @property
    def is_editable(self) -> bool:
        return self.status in {self.CharacterStatus.DRAFT, self.CharacterStatus.REVISION}


class EventReport(TimeStampedModel):
    class EventStatus(models.TextChoices):
        PENDING = "pending", _("На рассмотрении")
        APPROVED = "approved", _("Одобрено")
        REJECTED = "rejected", _("Отклонено")

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="event_reports")
    title = models.CharField(max_length=255, verbose_name=_("Название события"))
    location = models.CharField(max_length=255, blank=True, verbose_name=_("Локация"))
    event_date = models.DateField(null=True, blank=True, verbose_name=_("Дата события"))
    summary = models.TextField(verbose_name=_("Описание события"))
    outcome = models.TextField(verbose_name=_("Итоги"))
    status = models.CharField(max_length=16, choices=EventStatus.choices, default=EventStatus.PENDING)
    admin_notes = models.TextField(blank=True, verbose_name=_("Заметки администрации"))

    class Meta(TimeStampedModel.Meta):
        verbose_name = _("Отчет о событии")
        verbose_name_plural = _("Отчеты о событиях")

    def __str__(self) -> str:
        return f"{self.title} — {self.get_status_display()}"

    @property
    def can_edit(self) -> bool:
        return self.status == self.EventStatus.PENDING
