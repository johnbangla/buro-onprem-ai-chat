from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name='Table',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=128, unique=True)),
                ('domain', models.CharField(default='dw', max_length=64)),
                ('description', models.TextField(blank=True)),
            ],
        ),
        migrations.CreateModel(
            name='Column',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=128)),
                ('dtype', models.CharField(blank=True, max_length=64)),
                ('is_sensitive', models.BooleanField(default=False)),
                ('description', models.TextField(blank=True)),
                ('table', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='columns', to='sqlrouter.table')),
            ],
            options={'unique_together': {('table', 'name')}},
        ),
        migrations.CreateModel(
            name='JoinRule',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('left_column', models.CharField(max_length=128)),
                ('right_column', models.CharField(max_length=128)),
                ('join_type', models.CharField(default='INNER', max_length=16)),
                ('note', models.TextField(blank=True)),
                ('left_table', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='join_left', to='sqlrouter.table')),
                ('right_table', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='join_right', to='sqlrouter.table')),
            ],
        ),
    ]
