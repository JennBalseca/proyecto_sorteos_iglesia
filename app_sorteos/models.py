from django.db import models
from django.contrib.auth.models import AbstractUser

# 1. Tabla de Usuarios
# Se utiliza AbstractUser para la autenticación segura, y se añaden los campos solicitados.
class Usuario(AbstractUser):
    # Campos heredados de AbstractUser: username, first_name, last_name, email, password
    cedula = models.CharField(max_length=20, unique=True, verbose_name="Número de Cédula")
    telefono = models.CharField(max_length=20, blank=True, null=True, verbose_name="Teléfono")
    
    # Campo 'rol' para diferenciar entre administradores y clientes
    ROL_CHOICES = (
        ('ADMIN', 'Administrador'),
        ('CLIENTE', 'Cliente'),
    )
    rol = models.CharField(max_length=10, choices=ROL_CHOICES, default='CLIENTE', verbose_name="Rol")

    # El campo 'nombre_participante' se puede mapear a first_name y last_name de AbstractUser o crearlo como un campo adicional si se prefiere un solo campo para el nombre.
    # Por simplicidad, usaremos first_name y last_name.

    # Fix para el error de SystemCheckError al heredar de AbstractUser
    # Se añaden related_name para evitar conflictos con el modelo User de Django
    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name=('groups'),
        blank=True,
        help_text=(
            'The groups this user belongs to. A user will get all permissions '
            'granted to each of their groups.'
        ),
        related_name="usuario_set",
        related_query_name="usuario",
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name=('user permissions'),
        blank=True,
        help_text=('Specific permissions for this user.'),
        related_name="usuario_set",
        related_query_name="usuario",
    )

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


# 2. Tabla de Premios
# Se mantiene una tabla por separado para los premios para poder relacionarlos con las rifas.
class Premio(models.Model):
    primer_lugar = models.CharField(max_length=200, verbose_name="Premio Primer Lugar")
    segundo_lugar = models.CharField(max_length=200, blank=True, null=True, verbose_name="Premio Segundo Lugar")
    tercer_lugar = models.CharField(max_length=200, blank=True, null=True, verbose_name="Premio Tercer Lugar")

    def __str__(self):
        return self.primer_lugar


# 3. Tabla de Rifas
# Se usa ManyToManyField para relacionar una rifa con múltiples premios.
class Rifa(models.Model):
    nombre_misa = models.CharField(max_length=200, verbose_name="Nombre de la Misa")
    fecha = models.DateField(verbose_name="Fecha")
    premios = models.ManyToManyField(Premio, related_name='rifas', verbose_name="Premios")
    
    def __str__(self):
        return f"{self.nombre_misa} - {self.fecha}"


# 4. Tabla de Inscripción (Boletos comprados)
# Se usa ForeignKey para relacionar la inscripción con un usuario y una rifa.
class Inscripcion(models.Model):
    nombre_participante = models.CharField(max_length=100, verbose_name="Nombre del Participante")
    numero_celular = models.CharField(max_length=20, verbose_name="Número de Celular")
    boletos_comprados = models.PositiveIntegerField(verbose_name="Boletos Comprados")
    
    # Usaremos una relación para los boletos
    # Relación con el usuario que se inscribe
    participante = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='inscripciones', verbose_name="Usuario Participante")
    
    # Relación con la rifa en la que se inscribe
    rifa = models.ForeignKey(Rifa, on_delete=models.CASCADE, related_name='inscripciones', verbose_name="Rifa de la Inscripción")
    
    # Campo para los IDs de los boletos. Podría ser un campo separado si cada boleto tiene un ID único.
    # Por ahora, se mantiene como un campo de texto para almacenar los IDs.
    id_boletos = models.TextField(blank=True, null=True, verbose_name="IDs de Boletos")
    
    def __str__(self):
        return f"Inscripción de {self.nombre_participante} en {self.rifa.nombre_misa}"


# 5. Tabla de Información de Rifas
# Se usa OneToOneField para vincular una entrada de información a una sola rifa.
class InformacionDeRifas(models.Model):
    # Se utiliza una relación OneToOneField para vincular la información con una rifa específica
    rifa = models.OneToOneField(Rifa, on_delete=models.CASCADE, related_name='informacion', verbose_name="Rifa")
    
    # Se eliminan los campos 'nombre_misa' y 'fecha' para evitar redundancia, ya que se pueden acceder a través de la relación 'rifa'.
    # premios = models.TextField(verbose_name="Premios")
    
    # Se mantiene la relación con los premios a través de la tabla de Premios
    premios_ganados = models.ManyToManyField(Premio, related_name='rifas_ganadas', verbose_name="Premios Ganados")
    
    numero_participantes = models.PositiveIntegerField(verbose_name="Número de Participantes")
    nombre_ganadores = models.TextField(verbose_name="Nombres de Ganadores")
    boletos_comprados = models.PositiveIntegerField(verbose_name="Boletos Comprados")
    ganancias = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Ganancias")

    def __str__(self):
        return f"Información de {self.rifa.nombre_misa}"