from flask import Flask, render_template, request, redirect, url_for, session
import psycopg2

app = Flask(__name__)
app.secret_key = "clave_super_secreta_123"  # sesiones

# --- CONFIGURACION BASE DE DATOS ---
DB_HOST = "localhost"
DB_NAME = "kirakira_db"
DB_USER = "postgres"
DB_PASS = "postgres"


def conectar_bd():
    return psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS,
    )


def roles_en_bd(rol_formulario):
    if not rol_formulario:
        return ()

    rol = rol_formulario.strip().lower()
    if rol == "administrador":
        return ("Administrador",)
    if rol in ("empleado", "vendedor"):
        # Compatibilidad con datos viejos que aun usan "Vendedor"
        return ("Empleado", "Vendedor")
    return ()


def rol_canonico(rol_bd):
    if rol_bd in ("Empleado", "Vendedor"):
        return "Empleado"
    return rol_bd


def normalizar_usuario(usuario):
    # Permite login con mayusculas/minusculas y espacios accidentales
    return "".join((usuario or "").split()).lower()


@app.route("/")
def home():
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    EMPRESA_NOMBRE = "Kira Kira"
    COLOR_PRIMARIO = "#FF6B6B"

    if request.method == "POST":
        usuario_ingresado = normalizar_usuario(request.form.get("usuario"))
        password_ingresado = request.form.get("password") or ""
        rol_seleccionado = request.form.get("rol")
        roles_validos = roles_en_bd(rol_seleccionado)

        if not usuario_ingresado or not password_ingresado or not roles_validos:
            return "Usuario incorrecto o rol no valido"

        conexion = conectar_bd()
        cursor = conexion.cursor()

        try:
            cursor.execute(
                """
                SELECT id, usuario, rol
                FROM usuarios
                WHERE REPLACE(LOWER(usuario), ' ', '') = %s
                  AND password = %s
                  AND rol = ANY(%s)
                """,
                (usuario_ingresado, password_ingresado, list(roles_validos)),
            )
            usuario = cursor.fetchone()
        finally:
            cursor.close()
            conexion.close()

        if usuario:
            session["usuario_id"] = usuario[0]
            session["usuario_nombre"] = usuario[1]
            session["rol"] = rol_canonico(usuario[2])
            return redirect(url_for("dashboard"))
        return "Usuario incorrecto o rol no valido"

    return render_template(
        "index.html",
        empresa_nombre=EMPRESA_NOMBRE,
        color_primario=COLOR_PRIMARIO,
    )


@app.route("/dashboard")
def dashboard():
    if "usuario_id" not in session:
        return redirect(url_for("login"))

    rol = session["rol"]
    usuario = session["usuario_nombre"]

    if rol == "Administrador":
        return render_template("admin_dashboard.html", usuario=usuario, rol=rol)
    return render_template("empleado_dashboard.html", usuario=usuario, rol=rol)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True, port=5005)
