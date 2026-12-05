# pylint: disable=invalid-name
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("directory", "0006_rename_files"),
    ]

    operations = [
        migrations.AddField(
            model_name="person",
            name="safechurch_type",
            field=models.CharField(
                blank=True,
                choices=[
                    ("Member", "Church/Org Member"),
                    ("Leader", "Volunteer/Leader"),
                    ("Supervisor", "Team Leader"),
                    ("Board Member", "Staff/Board Member"),
                ],
                max_length=16,
                null=True,
                verbose_name="safecurch type",
            ),
        ),
    ]
