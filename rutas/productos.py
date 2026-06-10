"""
rutas/productos.py — Endpoints para la tabla "productos"
=========================================================
Cada función de este archivo es un ENDPOINT adaptado para la 
gestión de productos (CRUD completo).
"""

from fastapi import APIRouter, HTTPException, Request
from connect import get_conexion

# Configuramos el router para productos
router = APIRouter(prefix="/productos", tags=["Productos"])


# ─────────────────────────────────────────────
#  GET /productos/  →  Lista todos los productos
# ─────────────────────────────────────────────
@router.get("/")
def listar_productos():
    """Devuelve la lista completa de productos."""
    conexion = get_conexion()
    with conexion.cursor() as cursor:
        cursor.execute("SELECT * FROM productos")
        resultado = cursor.fetchall()   # fetchall → lista de filas
    conexion.close()
    return resultado


# ─────────────────────────────────────────────
#  GET /productos/{id}  →  Un producto por su ID
# ─────────────────────────────────────────────
@router.get("/{producto_id}")
def obtener_producto(producto_id: int):
    """
    Devuelve un producto según su ID.
    Si no existe, responde con error 404.
    """
    conexion = get_conexion()
    with conexion.cursor() as cursor:
        # %s evita SQL injection
        cursor.execute("SELECT * FROM productos WHERE id = %s", (producto_id,))
        producto = cursor.fetchone()   # fetchone → una sola fila o None
    conexion.close()

    if producto is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    return producto


# ─────────────────────────────────────────────
#  POST /productos/  →  Crea un producto nuevo
# ─────────────────────────────────────────────
@router.post("/")
async def crear_producto(request: Request):
    """
    Crea un producto nuevo en la base de datos.
    Recibe un JSON con los datos del producto:
      { "nombre": "Teclado Mecánico", "precio": 45.99, "stock": 15 }
    """
    datos = await request.json()

    conexion = get_conexion()
    with conexion.cursor() as cursor:
        sql = "INSERT INTO productos (nombre, precio, stock) VALUES (%s, %s, %s)"
        cursor.execute(sql, (datos["nombre"], datos.get("precio"), datos.get("stock", 0)))
        conexion.commit()           # Guarda los cambios en la BD
        nuevo_id = cursor.lastrowid # ID asignado automáticamente
    conexion.close()

    return {"id": nuevo_id, **datos}


# ─────────────────────────────────────────────
#  PUT /productos/{id}  →  Actualiza un producto
# ─────────────────────────────────────────────
@router.put("/{producto_id}")
async def actualizar_producto(producto_id: int, request: Request):
    """
    Actualiza los campos enviados de un producto existente.
    Solo se modifican los campos que vengan en el JSON.
    Si el producto no existe, responde con error 404.
    """
    datos = await request.json()

    if not datos:
        raise HTTPException(status_code=400, detail="No se enviaron datos para actualizar")

    # Construimos la cláusula SET dinámicamente con las llaves del JSON
    set_clause = ", ".join(f"{campo} = %s" for campo in datos)
    valores = list(datos.values()) + [producto_id]

    conexion = get_conexion()
    with conexion.cursor() as cursor:
        cursor.execute(f"UPDATE productos SET {set_clause} WHERE id = %s", valores)
        conexion.commit()
        filas_afectadas = cursor.rowcount

    if filas_afectadas == 0:
        conexion.close()
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    # Traemos el registro actualizado para confirmar visualmente
    with conexion.cursor() as cursor:
        cursor.execute("SELECT * FROM productos WHERE id = %s", (producto_id,))
        producto_actualizado = cursor.fetchone()
    conexion.close()

    return producto_actualizado


# ─────────────────────────────────────────────
#  DELETE /productos/{id}  →  Elimina un producto
# ─────────────────────────────────────────────
@router.delete("/{producto_id}")
def eliminar_producto(producto_id: int):
    """
    Elimina un producto por su ID.
    Si no existe, responde con error 404.
    """
    conexion = get_conexion()
    with conexion.cursor() as cursor:
        cursor.execute("DELETE FROM productos WHERE id = %s", (producto_id,))
        conexion.commit()
        filas_afectadas = cursor.rowcount
    conexion.close()

    if filas_afectadas == 0:
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    return {"mensaje": f"Producto con ID {producto_id} eliminado correctamente"}