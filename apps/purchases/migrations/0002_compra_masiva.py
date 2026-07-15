import django.db.models.deletion
from django.db import migrations, models


def migrar_datos_existentes(apps, schema_editor):
    Compra = apps.get_model('purchases', 'Compra')
    CompraItem = apps.get_model('purchases', 'CompraItem')
    for compra in Compra.objects.all():
        CompraItem.objects.create(
            compra=compra,
            producto_id=compra.producto_id,
            cantidad=compra.cantidad,
            costo_unitario_usd=compra.costo_unitario_usd,
        )


class Migration(migrations.Migration):

    dependencies = [
        ('inventory', '0005_auto_20260623_2213'),
        ('purchases', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='CompraItem',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('cantidad', models.DecimalField(decimal_places=3, max_digits=12, verbose_name='Cantidad')),
                ('costo_unitario_usd', models.DecimalField(decimal_places=2, max_digits=10, verbose_name='Costo Unitario (USD)')),
                ('compra', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='items', to='purchases.compra', verbose_name='Compra')),
                ('producto', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='compra_items', to='inventory.producto', verbose_name='Producto')),
            ],
            options={
                'verbose_name': 'Detalle de Compra',
                'verbose_name_plural': 'Detalles de Compra',
            },
        ),
        migrations.AddField(
            model_name='compra',
            name='proveedor_nombre',
            field=models.CharField(default='', max_length=200, verbose_name='Proveedor'),
        ),
        migrations.RunPython(migrar_datos_existentes, migrations.RunPython.noop),
        migrations.RemoveField(
            model_name='compra',
            name='cantidad',
        ),
        migrations.RemoveField(
            model_name='compra',
            name='costo_unitario_usd',
        ),
        migrations.RemoveField(
            model_name='compra',
            name='producto',
        ),
    ]
