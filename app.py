from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = "cambio_esto_por_una_clave_segura"  # cámbialo antes de subir a GitHub

# Helper para obtener el diccionario de usuarios desde la sesión
def get_usuarios():
    return session.get("usuarios", {})

def save_usuarios(usuarios):
    session["usuarios"] = usuarios

@app.route("/", methods=["GET"])
def home():
    # Si ya hay usuario en sesión, redirige a /inicio
    if session.get("usuario"):
        return redirect(url_for("inicio"))
    return redirect(url_for("login"))

@app.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        color = request.form.get("color", "#ffffff")
        usuarios = get_usuarios()

        if not username or not password:
            flash("Ingrese usuario y contraseña.", "error")
            return render_template("registro.html")

        if username in usuarios or username == "admin":
            flash("El nombre de usuario ya existe.", "error")
            return render_template("registro.html")

        usuarios[username] = {"password": password, "color": color}
        save_usuarios(usuarios)
        flash("Registro exitoso. Ya puedes iniciar sesión.", "success")
        return redirect(url_for("login"))

    return render_template("registro.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        # Caso admin
        if username == "admin" and password == "12345678":
            session["usuario"] = "admin"
            session["fondo"] = "azul-admin"  # 👈 usamos clase definida en base.html
            flash("Bienvenido admin.", "success")
            return redirect(url_for("inicio"))

        usuarios = get_usuarios()
        if username in usuarios and usuarios[username]["password"] == password:
            session["usuario"] = username
            # Guardamos el color como clase (ej: "rojo", "verde", "azul")
            color = usuarios[username].get("color", "")
            session["fondo"] = color if color else "fondo-default"
            flash(f"Bienvenido, {username}.", "success")
            return redirect(url_for("inicio"))

        flash("Credenciales inválidas.", "error")
        return render_template("login.html")

    # GET
    if session.get("usuario"):
        return redirect(url_for("inicio"))
    return render_template("login.html")

@app.route("/inicio")
def inicio():
    usuario = session.get("usuario")
    if not usuario:
        return redirect(url_for("login"))

    fondo = session.get("fondo", "fondo-default")
    return render_template("inicio.html", usuario=usuario, fondo=fondo)

@app.route("/logout")
def logout():
    # Limpiar datos de sesión
    session.pop("usuario", None)
    session.pop("fondo", None)
    flash("Sesión cerrada.", "info")
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)
