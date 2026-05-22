from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("safety", "0003_complaintreport_complaintevidence"),
    ]

    operations = [
        migrations.AddField(
            model_name="complaintreport",
            name="status",
            field=models.CharField(
                choices=[
                    ("Pending", "Pending"),
                    ("Reviewing", "Reviewing"),
                    ("Resolved", "Resolved"),
                ],
                default="Pending",
                max_length=20,
            ),
        ),
    ]
