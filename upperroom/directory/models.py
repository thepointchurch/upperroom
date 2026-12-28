import base64
import re
import uuid
from datetime import date

from django.conf import settings
from django.db import models
from django.db.models.functions import Concat
from django.urls import reverse
from django.utils.functional import cached_property
from django.utils.translation import gettext_lazy as _

from ..search.managers import SearchManager


class FamilyCurrentManager(models.Manager):  # pylint: disable=too-few-public-methods
    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .filter(is_current=True)
            .select_related("husband", "wife")
            .prefetch_related(
                "members",
            )
        )


class FamilyArchivedManager(models.Manager):  # pylint: disable=too-few-public-methods
    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .filter(is_current=True, is_archived=True)
            .select_related("husband", "wife")
            .prefetch_related(
                "members",
            )
        )


class FamilyActiveManager(models.Manager):  # pylint: disable=too-few-public-methods
    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .filter(is_current=True, is_archived=False)
            .select_related("husband", "wife")
            .prefetch_related(
                "members",
            )
        )


def get_family_photo_filename(instance, filename):  # pylint: disable=unused-argument
    instance_uuid = str(instance.uuid)
    uuid_path = "/".join([instance_uuid[i : i + 2] for i in range(0, 8, 2)] + [instance_uuid])
    return f"directory/family/{uuid_path}/photo.jpg"


def get_family_thumbnail_filename(instance, filename):  # pylint: disable=unused-argument
    instance_uuid = str(instance.uuid)
    uuid_path = "/".join([instance_uuid[i : i + 2] for i in range(0, 8, 2)] + [instance_uuid])
    return f"directory/family/{uuid_path}/thumbnail.jpg"


class FamilySearchManager(SearchManager):  # pylint: disable=too-few-public-methods
    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .filter(is_current=True)
            .select_related("husband", "wife")
            .prefetch_related("members")
            .alias(
                members__full_name=Concat(
                    "members__name",
                    models.Value(" "),
                    models.Case(
                        models.When(members__surname_override__isnull=True, then="name"),
                        default="members__surname_override",
                    ),
                )
            )
        )

    def get_custom_filter(self, request=None):
        if request is not None and request.user and request.user.has_perm("directory.can_view"):
            return super().get_custom_filter(request)
        return models.Q(pk__in=[])


class Family(models.Model):
    id = models.BigAutoField(primary_key=True, serialize=False, verbose_name="ID")
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True, verbose_name="UUID")
    name = models.CharField(max_length=64, verbose_name=_("name"))
    phone_home = models.CharField(max_length=15, null=True, blank=True, verbose_name=_("home phone"))
    phone_mobile = models.CharField(max_length=15, null=True, blank=True, verbose_name=_("mobile phone"))
    email = models.EmailField(null=True, blank=True, verbose_name=_("email"))
    street = models.CharField(max_length=128, null=True, blank=True, verbose_name=_("street"))
    suburb = models.CharField(max_length=64, null=True, blank=True, verbose_name=_("suburb"))
    postcode = models.CharField(max_length=6, null=True, blank=True, verbose_name=_("postcode"))
    is_current = models.BooleanField(default=True, verbose_name=_("current"))
    is_archived = models.BooleanField(default=False, verbose_name=_("archived"))

    husband = models.ForeignKey(
        "Person",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name=_("husband"),
    )
    wife = models.ForeignKey(
        "Person",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name=_("wife"),
    )
    anniversary = models.DateField(null=True, blank=True, verbose_name=_("anniversary"))

    photo = models.ImageField(null=True, blank=True, upload_to=get_family_photo_filename)
    photo_thumbnail = models.ImageField(
        null=True,
        blank=True,
        editable=False,
        upload_to=get_family_thumbnail_filename,
    )

    objects = models.Manager()
    current_objects = FamilyCurrentManager()
    archived_objects = FamilyArchivedManager()
    active_objects = FamilyActiveManager()
    search_objects = FamilySearchManager(
        name="icontains",
        members__name="icontains",
        members__surname_override="icontains",
        members__full_name="icontains",
    )

    class Meta:
        ordering = ["name"]
        indexes = [
            models.Index(fields=["name"]),
            models.Index(fields=["is_current"]),
        ]
        verbose_name = _("family")
        verbose_name_plural = _("families")
        permissions = [
            ("can_view", "Can view the directory"),
        ]

    def __str__(self):
        members = []
        people = self.members.all()
        if self.is_current:
            people = people.filter(is_current=True)
        for member in people:
            members.append(member.name)
        return f"{self.name} ({', '.join(members)})"

    def spouse_ids(self):
        ids = []
        if self.husband and self.husband.is_current:
            ids.append(self.husband.id)
        if self.wife and self.wife.is_current:
            ids.append(self.wife.id)
        return ids

    @cached_property
    def current_members(self):
        return self.members.filter(is_current=True)

    @cached_property
    def spouses(self):
        return self.current_members.filter(id__in=self.spouse_ids())

    @cached_property
    def siblings(self):
        return self.current_members.exclude(id__in=self.spouse_ids())

    @cached_property
    def anniversarydate(self):
        return self.anniversary.replace(year=2000)

    @cached_property
    def anniversary_age(self):
        if self.anniversary:
            today = date.today()
            this_year = self.anniversary.replace(year=today.year)
            age = today.year - self.anniversary.year
            if this_year > today:
                age -= 1
            return age
        return None

    @property
    def phone_home_intl(self):
        return re.sub(r"^0", "+61", self.phone_home.replace(" ", ""))

    @property
    def phone_mobile_intl(self):
        return re.sub(r"^0", "+61", self.phone_mobile.replace(" ", ""))

    @property
    def first_letter(self):
        return self.name[0].lower()  # ty: ignore[not-subscriptable]

    @cached_property
    def photo_base64(self):
        return base64.b64encode(self.photo.file.file.read()).decode("ascii")

    def get_absolute_url(self):
        return reverse("directory:detail", kwargs={"pk": self.pk})

    def save(self, *args, **kwargs):  # pylint: disable=signature-differs
        super().save(*args, **kwargs)
        for member in self.members.all():
            if member.user:
                member.user.last_name = self.name
                if self.email and not member.email:
                    member.user.email = self.email
            if not self.is_current:
                member.is_current = False
            member.save()


class PersonCurrentManager(models.Manager):  # pylint: disable=too-few-public-methods
    def get_queryset(self):
        return super().get_queryset().filter(is_current=True, family__is_current=True).select_related("family")


class Person(models.Model):
    GENDER_MALE = "M"
    GENDER_FEMALE = "F"
    GENDER_CHOICES = (
        (GENDER_MALE, _("Male")),
        (GENDER_FEMALE, _("Female")),
    )

    class SafechurchType(models.TextChoices):
        MEMBER = "Member", _("Church/Org Member")
        LEADER = "Leader", _("Volunteer/Leader")
        SUPERVISOR = "Supervisor", _("Team Leader")
        BOARD_MEMBER = "Board Member", _("Staff/Board Member")

    id = models.BigAutoField(primary_key=True, serialize=False, verbose_name="ID")
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True, verbose_name="UUID")

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        verbose_name=_("user"),
    )
    family = models.ForeignKey(Family, on_delete=models.CASCADE, related_name="members", verbose_name=_("family"))

    order = models.SmallIntegerField(null=True, blank=True, verbose_name=_("order"))

    name = models.CharField(max_length=64, verbose_name=_("name"))
    suffix = models.CharField(max_length=8, null=True, blank=True, verbose_name=_("suffix"))
    surname_override = models.CharField(max_length=64, null=True, blank=True, verbose_name=_("surname"))
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, null=True, blank=True, verbose_name=_("gender"))
    birthday = models.DateField(null=True, blank=True, verbose_name=_("birthday"))
    email = models.EmailField(null=True, blank=True, verbose_name=_("email"))
    phone_mobile = models.CharField(max_length=15, null=True, blank=True, verbose_name=_("mobile phone"))
    phone_work = models.CharField(max_length=15, null=True, blank=True, verbose_name=_("work phone"))
    hobbies = models.TextField(null=True, blank=True, verbose_name=_("hobbies"))
    helps = models.TextField(null=True, blank=True, verbose_name=_("helps"))
    is_member = models.BooleanField(default=True, verbose_name=_("member"))
    is_current = models.BooleanField(default=True, verbose_name=_("current"))

    safechurch_type = models.CharField(
        max_length=16, choices=SafechurchType, null=True, blank=True, verbose_name=_("safecurch type")
    )

    objects = models.Manager()
    current_objects = PersonCurrentManager()

    class Meta:
        ordering = ["order", "id", "name"]  # I wish there was a better way
        indexes = [
            models.Index(fields=["order", "id", "name"]),
            models.Index(fields=["is_current"]),
        ]
        verbose_name = _("person")
        verbose_name_plural = _("people")

    def __str__(self):
        return self.fullname

    @property
    def fullname(self):
        if self.suffix:
            return f"{self.name} {self.surname} ({self.suffix})"
        return f"{self.name} {self.surname}"

    @property
    def name_with_suffix(self):
        if self.suffix:
            return f"{self.name} ({self.suffix})"
        return self.name

    @property
    def surname(self):
        if self.surname_override:
            return self.surname_override
        return self.family.name

    @property
    def birthdate(self):
        return self.birthday.replace(year=2000)

    @property
    def phone_mobile_intl(self):
        return re.sub(r"^0", "+61", self.phone_mobile.replace(" ", ""))

    @property
    def phone_work_intl(self):
        return re.sub(r"^0", "+61", self.phone_work.replace(" ", ""))

    @cached_property
    def has_roster(self):
        return self.roles.count() > 0

    @cached_property
    def find_email(self):
        if self.email:
            return self.email
        if self.family.email:
            return self.family.email
        return None

    def clean(self):
        if self.hobbies:
            self.hobbies = re.sub(r"(?:\r?\n)+", "\n", self.hobbies)
        if self.helps:
            self.helps = re.sub(r"(?:\r?\n)+", "\n", self.helps)

    def save(self, *args, **kwargs):  # pylint: disable=signature-differs
        super().save(*args, **kwargs)
        if self.user:
            self.user.first_name = self.name
            self.user.last_name = self.surname
            self.user.email = self.email or self.family.email
            self.user.is_active = self.is_current
            self.user.save()
