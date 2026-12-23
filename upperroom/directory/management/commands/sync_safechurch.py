# pylint: disable=no-member,too-many-arguments,too-many-instance-attributes,too-many-locals

import logging

import requests
from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils.translation import gettext_lazy as _

from ...models import Person

logger = logging.getLogger()
logger.setLevel(logging.WARNING)


_SMC_FIELD_MAP = {
    "firstname": "name",
    "surname": "surname",
    "type": "safechurch_type",
    "email": "find_email",
}


def person_to_dict(person):
    return {"type": "Member"} | {
        k: getattr(person, v) for k, v in _SMC_FIELD_MAP.items() if getattr(person, v) is not None
    }


def compare_trainees(sc_trainee, person):
    person_dict = person_to_dict(person)
    return {
        field: person_dict.get(field)
        for field in _SMC_FIELD_MAP
        if sc_trainee.get(field) != person_dict.get(field, "")
    }


class Command(BaseCommand):
    help = _("Update trainees in Safe Ministry Check from the directory.")

    def add_arguments(self, parser):
        parser.add_argument("--domain", dest="domain", help=_("The account subdomain"))
        parser.add_argument("--api-key", dest="api_key", help=_("API key"))
        parser.add_argument(
            "--dry-run",
            dest="dry_run",
            action="store_true",
            help=_("Don't take any action, only show what would be done"),
        )

    def handle(self, *args, **options):
        base_url = (
            f"https://{options.get('domain') or settings.SAFE_CHURCH_DOMAIN}.safeministrycheck.com.au/api/people"
        )
        sc_api = requests.Session()
        sc_api.headers.update({"X-API-Key": options.get("api_key") or settings.SAFE_CHURCH_API_KEY})

        current_trainees = {
            p["other_sys_id"]: p for p in sc_api.get(base_url).json().get("people", []) if p.get("other_sys_id")
        }
        required_trainees = {
            str(p.uuid): p for p in Person.current_objects.filter(is_member=True, family__is_archived=False)
        }

        # update existing
        for uuid in set(required_trainees) & set(current_trainees):
            if updated_fields := compare_trainees(current_trainees[uuid], required_trainees[uuid]):
                if options["dry_run"]:
                    self.stdout.write(
                        self.style.NOTICE(
                            _("Update trainee {id}: {data}").format(
                                id=current_trainees[uuid].get("smc_id"), data=updated_fields
                            )
                        )
                    )
                else:
                    sc_api.put(f"{base_url}/{current_trainees[uuid]['smc_id']}", json=updated_fields)
                    self.stdout.write(
                        self.style.NOTICE(
                            _("Updated trainee {id}: {data}").format(
                                id=current_trainees[uuid].get("smc_id"), data=updated_fields
                            )
                        )
                    )

        # disable old
        for uuid in set(current_trainees) - set(required_trainees):
            trainee = current_trainees[uuid]
            self.stdout.write(
                self.style.NOTICE(
                    _(
                        "Archive trainee {id} ({firstname} {surname})".format(  # noqa: INT002 # pylint: disable=C0209
                            id=trainee.get("smc_id"),
                            firstname=trainee.get("firstname"),
                            surname=trainee.get("surname"),
                        )
                    )
                )
            )

        # create new
        for uuid in set(required_trainees) - set(current_trainees):
            person_data = {"other_sys_id": str(uuid)} | {
                k: v for k, v in person_to_dict(required_trainees[uuid]).items() if v is not None
            }
            if options["dry_run"]:
                self.stdout.write(self.style.NOTICE(_("Create new trainee: {data}").format(data=person_data)))
            else:
                sc_api.post(base_url, json=person_data)
                self.stdout.write(self.style.SUCCESS(_("Created new trainee: {data}").format(data=person_data)))
