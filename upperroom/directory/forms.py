from django.forms import DateInput, ModelForm, NumberInput, TelInput
from django.forms.models import inlineformset_factory, modelform_factory

from .admin import FamilyForm as AdminFamilyForm
from .models import Family, Person


class PersonForm(ModelForm):
    class Meta:
        model = Person
        fields = [
            "name",
            "suffix",
            "surname_override",
            "email",
            "phone_mobile",
            "phone_work",
            "gender",
            "birthday",
            "hobbies",
            "helps",
        ]
        widgets = {
            "birthday": DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "phone_mobile": TelInput(),
            "phone_work": TelInput(),
        }


PersonInlineFormSet = inlineformset_factory(Family, Person, form=PersonForm, extra=1, can_delete=False)

FamilyForm = modelform_factory(
    Family,
    form=AdminFamilyForm,
    fields=[
        "name",
        "street",
        "suburb",
        "postcode",
        "phone_home",
        "phone_mobile",
        "email",
        "husband",
        "wife",
        "anniversary",
    ],
    widgets={
        "anniversary": DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        "phone_home": TelInput(),
        "phone_mobile": TelInput(),
        "postcode": NumberInput(),
    },
)
