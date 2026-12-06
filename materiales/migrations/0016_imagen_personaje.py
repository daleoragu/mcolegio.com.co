from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("materiales", "0015_imagen_dibujo"),
    ]

    operations = [
        migrations.AddField(
            model_name="imagen",
            name="personaje",
            field=models.JSONField(
                blank=True,
                help_text="Si es «Mi personaje»: {look, escena} (cómo se ve, pose y globo), para volver a editarlo.",
                null=True,
            ),
        ),
    ]
