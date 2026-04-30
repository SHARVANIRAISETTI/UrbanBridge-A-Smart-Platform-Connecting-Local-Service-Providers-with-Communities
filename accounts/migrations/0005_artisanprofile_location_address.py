# Generated manually to add location_address field

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0004_artisanprofile_profile_picture_url_notification'),
    ]

    operations = [
        migrations.AddField(
            model_name='artisanprofile',
            name='location_address',
            field=models.CharField(blank=True, help_text='Full address', max_length=255, null=True),
        ),
    ]