# pylint: disable=invalid-name
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("directory", "0007_add_safechurch_type"),
    ]

    operations = [
        migrations.AddField(
            model_name="person",
            name="helps",
            field=models.TextField(blank=True, null=True, verbose_name="helps"),
        ),
        migrations.AddField(
            model_name="person",
            name="hobbies",
            field=models.TextField(blank=True, null=True, verbose_name="hobbies"),
        ),
    ]
