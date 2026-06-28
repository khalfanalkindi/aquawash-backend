from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('sales', '0002_customer_address_customer_contact_person_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='customer',
            name='custom_id',
            field=models.CharField(blank=True, db_index=True, max_length=50),
        ),
    ]
