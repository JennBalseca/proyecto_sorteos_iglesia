from django.shortcuts import render, redirect
from django.http import JsonResponse
import json
from .models import Rifa, Inscripcion, Usuario # ¡Importamos el modelo Usuario!

def index(request):
    """
    Vista principal que muestra la interfaz inicial.
    """
    return render(request, 'app_sorteos/index.html')

def comprar_boletos(request):
    """
    Vista para que los clientes seleccionen y compren boletos.
    """
    # En un entorno real, tendrías que seleccionar la rifa activa.
    # Por ahora, vamos a asumir que solo hay una rifa y la obtenemos.
    # Si no existe, podemos crear una de ejemplo.
    try:
        rifa_actual = Rifa.objects.get(id=1)
    except Rifa.DoesNotExist:
        # Creamos una rifa de ejemplo si no existe
        rifa_actual = Rifa.objects.create(
            nombre_misa="Sorteo Solidario de Ejemplo",
            fecha="2025-01-01"
        )

    # Obtenemos todos los boletos comprados para la rifa actual
    inscripciones = Inscripcion.objects.filter(rifa=rifa_actual)
    numeros_comprados = []
    for inscripcion in inscripciones:
        if inscripcion.id_boletos:
            # Asumimos que id_boletos es un string en formato JSON de una lista de números.
            boletos_list = json.loads(inscripcion.id_boletos)
            numeros_comprados.extend(boletos_list)

    if request.method == 'POST':
        # Lógica para procesar la compra de boletos
        numeros_seleccionados_json = request.POST.get('numeros_seleccionados')
        if numeros_seleccionados_json:
            numeros_seleccionados = json.loads(numeros_seleccionados_json)
            
            # Aquí se debería asociar a un usuario. Por ahora, creamos una inscripción genérica.
            # En un proyecto real, usarías request.user
            # Por simplicidad, asumiremos un participante genérico o el primero que encuentres
            try:
                # La clase Usuario ahora está definida gracias a la importación
                participante_generico = Usuario.objects.first()
                if not participante_generico:
                    # Si no hay usuarios, creamos uno de ejemplo.
                    participante_generico = Usuario.objects.create_user(username='participante_ejemplo', password='password123')
            except Exception as e:
                # Si hay un error, lo manejamos.
                return JsonResponse({"error": f"Error al obtener o crear usuario: {str(e)}"}, status=400)
            
            # Creamos una nueva inscripción
            nueva_inscripcion = Inscripcion.objects.create(
                nombre_participante="Participante Nuevo",
                numero_celular="123456789",
                boletos_comprados=len(numeros_seleccionados),
                participante=participante_generico,
                rifa=rifa_actual,
                id_boletos=numeros_seleccionados_json
            )
            return redirect('index')

    context = {
        'numeros_comprados_json': json.dumps(numeros_comprados)
    }
    return render(request, 'app_sorteos/comprar_boletos.html', context)

def sorteo_numeros(request):
    """
    Vista para que el administrador realice el sorteo.
    """
    try:
        rifa_actual = Rifa.objects.get(id=1)
    except Rifa.DoesNotExist:
        # Si no hay rifa, no se puede sortear
        return render(request, 'app_sorteos/sorteo_numeros.html', {'numeros_comprados_json': '[]'})

    # Obtenemos todos los boletos comprados para la rifa actual
    inscripciones = Inscripcion.objects.filter(rifa=rifa_actual)
    numeros_comprados = []
    for inscripcion in inscripciones:
        if inscripcion.id_boletos:
            # Asumimos que id_boletos es un string en formato JSON de una lista de números.
            boletos_list = json.loads(inscripcion.id_boletos)
            numeros_comprados.extend(boletos_list)
    
    context = {
        'numeros_comprados_json': json.dumps(numeros_comprados)
    }
    return render(request, 'app_sorteos/sorteo_numeros.html', context)