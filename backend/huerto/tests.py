import uuid
from datetime import date, datetime
from decimal import Decimal
from django.test import TransactionTestCase
from django.db import connection, IntegrityError
from .models import *


class CultivoCompletoModelsTest(TransactionTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        prev_autocommit = connection.get_autocommit()
        connection.set_autocommit(True)
        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS usuarios(
                    id_usuarios INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) NOT NULL UNIQUE,
                    email VARCHAR(100) NOT NULL UNIQUE,
                    password VARCHAR(128) NOT NULL,
                    rol VARCHAR(20) NULL,
                    fecha_registro DATETIME(6) NOT NULL
                    );
                """)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS cultivos(
                    id_cultivos INT AUTO_INCREMENT PRIMARY KEY,
                    usuario_id INT NOT NULL,
                    nombre_tipo VARCHAR(100) NOT NULL,
                    ubicacion_torre VARCHAR(100) NOT NULL,
                    fecha_siembra DATE NOT NULL,
                    fecha_estimada_cosecha DATE NULL,
                    estado VARCHAR(30) NULL,
                    CONSTRAINT fk_cultivos_usuario
                    FOREIGN KEY (usuario_id) REFERENCES usuarios (id_usuarios)
                    );
                """)
        finally:
            connection.set_autocommit(prev_autocommit)

    def setUp(self):
        sufijo = uuid.uuid4().hex[:8]

        self.usuario = Usuarios.objects.create(
            username=f"chuchito_{sufijo}",
            email=f"chuchito_{sufijo}@gmail.com",
            password="1234abcd",
            rol="Administrador",
        )
        self.cultivo = Cultivos.objects.create(
            usuario=self.usuario,
            nombre_tipo="Lechuga Romana",
            ubicacion_torre="Torre a- Nivel 1",
            fecha_siembra=date(2026, 3, 1),
            fecha_estimada_cosecha=date(2026, 5, 1),
            estado="En Crecimiento",
        )

    def test_creacion_usuario(self):
        self.assertTrue(self.usuario.username.startswith("chuchito"))
        self.assertEqual(self.usuario.rol, "Administrador")
        self.assertIsNotNone(self.usuario.id_usuarios)

    def test_creacion_cultivo(self):
        self.assertEqual(self.cultivo.nombre_tipo, "Lechuga Romanaa")
        self.assertEqual(self.cultivo.usuario, self.usuario)
        self.assertEqual(self.cultivo.estado, "En Crecimiento")
        self.assertIsNotNone(self.cultivo.id_cultivos)

    def test_error_username_duplicado(self):
        with self.assertRaises(IntegrityError):
            Usuarios.objects.create(
                username=self.usuario.username,
                email=f"otro_{uuid.uuid4().hex[:6]}@gmail.com",
                password="otro_password",
                rol="Empleado",
            )
