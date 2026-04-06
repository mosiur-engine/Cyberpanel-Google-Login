from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='GoogleAuthUser',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('google_email', models.EmailField(max_length=254, unique=True)),
                ('google_name', models.CharField(blank=True, default='', max_length=255)),
                ('google_picture', models.URLField(blank=True, default='', max_length=500)),
                ('google_sub', models.CharField(help_text='Google unique user ID', max_length=255, unique=True)),
                ('cyberpanel_user', models.CharField(default='admin', help_text='CyberPanel username to authenticate as', max_length=50)),
                ('is_active', models.BooleanField(default=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('last_login', models.DateTimeField(auto_now=True)),
            ],
            options={
                'verbose_name': 'Google Auth User',
                'verbose_name_plural': 'Google Auth Users',
                'db_table': 'google_auth_users',
            },
        ),
    ]
