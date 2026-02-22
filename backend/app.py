from flask import Flask, render_template, request, redirect, url_for, session
import psycopg2

app = Flask(__name__)
app.secret_key = "clave_super_secreta_123"  # Necesario para sesiones

# --- CONFIGURACIÓN BASE DE DATOS ---
DB_HOST = "localhost"
DB_NAME = "kirakira_db"
DB_USER = "postgres"
DB_PASS = "postgres"

def conectar_bd():
    return psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )

# 🔥 HOME - Redirige a login
@app.route("/")
def home():
    return redirect(url_for("login"))

# 🔥 LOGIN - Kira Kira
@app.route("/login", methods=["GET", "POST"])
def login():
    EMPRESA_ID = 1  # Kira Kira
    EMPRESA_NOMBRE = "Kira Kira"
    COLOR_PRIMARIO = "#FF6B6B"  # Ajusta el color según tu diseño

    if request.method == "POST":
        usuario_ingresado = request.form.get("usuario")
        password_ingresado = request.form.get("password")
        rol_seleccionado = request.form.get("rol")

        conexion = conectar_bd()
        cursor = conexion.cursor()

        cursor.execute("""
            SELECT id, usuario, rol FROM usuarios
            WHERE usuario = %s
            AND password = %s
            AND empresa_id = %s
            AND rol = %s
        """, (usuario_ingresado, password_ingresado, EMPRESA_ID, rol_seleccionado))

        usuario = cursor.fetchone()
        cursor.close()
        conexion.close()

        if usuario:
            # 🔐 GUARDAR EN SESIÓN
            session["usuario_id"] = usuario[0]
            session["usuario_nombre"] = usuario[1]
            session["rol"] = usuario[2]

            return redirect(url_for("dashboard"))

        else:
            return "❌ Usuario incorrecto o rol no válido"

    return render_template(
        "index.html",
        empresa_nombre=EMPRESA_NOMBRE,
        color_primario=COLOR_PRIMARIO
    )


# 🔥 DASHBOARD PROTEGIDO
@app.route("/dashboard")
def dashboard():
    # 🔐 PROTEGER RUTA
    if "usuario_id" not in session:
        return redirect(url_for("login"))

    rol = session["rol"]
    usuario = session["usuario_nombre"]

    if rol == "Administrador":
        return render_template(
            "admin_dashboard.html",
            usuario=usuario,
            rol=rol
        )
    else:
        return render_template(
            "empleado_dashboard.html",
            usuario=usuario,
            rol=rol
        )


# 🔥 LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True, port=5005)