from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import (
    LoginManager, UserMixin, login_user,
    login_required, logout_user, current_user
)
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
from datetime import date

app = Flask(__name__)
app.secret_key = 'cambia-esta-clave-por-una-muy-larga-y-aleatoria'

DB_NAME = 'gym.db'

# ----------------------------------------------------------------------
# Diccionario de rutinas semanales (0=Lunes ... 6=Domingo)
# ----------------------------------------------------------------------
RUTINAS = {
    0: {
        "nombre": "Pierna A 🦵",
        "emoji": "🦵",
        "tipo": "gym",
        "ejercicios": [
            "Sentadilla 3x12-15",
            "Prensa 3x12-15",
            "Extensión Cuádriceps 3x12-15",
            "Pantorrilla 3x15-20",
        ]
    },
    1: {
        "nombre": "Torso 1 💪",
        "emoji": "💪",
        "tipo": "gym",
        "ejercicios": [
            "Press Banca 3x12-15",
            "Press Inclinado 3x12-15",
            "Press Militar 3x12-15",
            "Tríceps 3x12-15",
        ]
    },
    2: {
        "nombre": "Descanso Activo 🧘",
        "emoji": "🧘",
        "tipo": "rest",
        "ejercicios": [
            "Caminata 30 min",
            "Stretching 15 min",
            "Foam rolling",
            "Hidratación extra",
        ]
    },
    3: {
        "nombre": "Pierna B 🍑",
        "emoji": "🍑",
        "tipo": "gym",
        "ejercicios": [
            "Sentadilla Búlgara 3x12-15",
            "Hip Thrust 3x15",
            "Curl Femoral 3x12-15",
            "Abductores 3x15-20",
            "Pantorrilla 3x15-20",
        ]
    },
    4: {
        "nombre": "Torso 2 🏋️",
        "emoji": "🏋️",
        "tipo": "gym",
        "ejercicios": [
            "Dominadas 3x12-15",
            "Remo 3x12-15",
            "Elevaciones Laterales 3x15",
            "Pájaros 3x15",
            "Curl Bíceps 3x12-15",
        ]
    },
    5: {
        "nombre": "Ocio 🎮",
        "emoji": "🎮",
        "tipo": "rest",
        "ejercicios": [
            "Actividad libre",
            "Descanso mental",
            "Tiempo en familia / amigos",
            "Hobby personal",
        ]
    },
    6: {
        "nombre": "Postura 🧍",
        "emoji": "🧍",
        "tipo": "posture",
        "ejercicios": [
            "Cat-Cow 2 min",
            "Psoas 1 min por lado",
            "Swimmers 3x20",
            "Y-W-T Raises 3 series",
            "Puente de Glúteo 3x15",
        ]
    },
}

HABITOS = ["Gimnasio", "Dieta", "Postura", "Agua", "Higiene Facial"]


# ----------------------------------------------------------------------
# Base de datos
# ----------------------------------------------------------------------
def crear_bd():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS progreso(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fecha TEXT,
        agua REAL,
        peso REAL
    )''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS usuarios(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )''')

    # Nueva tabla para el checklist de hábitos diarios
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS habitos_diarios(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        fecha TEXT NOT NULL,
        habito TEXT NOT NULL,
        completado INTEGER DEFAULT 0,
        UNIQUE(user_id, fecha, habito),
        FOREIGN KEY (user_id) REFERENCES usuarios(id)
    )''')

    conn.commit()
    conn.close()


crear_bd()

# ----------------------------------------------------------------------
# Flask-Login
# ----------------------------------------------------------------------
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Por favor inicia sesión para continuar.'


class Usuario(UserMixin):
    def __init__(self, id, username, password):
        self.id = id
        self.username = username
        self.password = password


@login_manager.user_loader
def load_user(user_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, password FROM usuarios WHERE id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    return Usuario(*row) if row else None


# ----------------------------------------------------------------------
# Autenticación
# ----------------------------------------------------------------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('inicio'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        password_confirm = request.form.get('password_confirm', '')

        if not username or not password:
            flash('El usuario y la contraseña son obligatorios.', 'error')
            return redirect(url_for('register'))

        if password != password_confirm:
            flash('Las contraseñas no coinciden.', 'error')
            return redirect(url_for('register'))

        password_hash = generate_password_hash(password)
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO usuarios (username, password) VALUES (?, ?)",
                (username, password_hash)
            )
            conn.commit()
        except sqlite3.IntegrityError:
            flash('Ese nombre de usuario ya existe.', 'error')
            return redirect(url_for('register'))
        finally:
            conn.close()

        flash('Cuenta creada. ¡Ahora inicia sesión!', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('inicio'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, username, password FROM usuarios WHERE username = ?",
            (username,)
        )
        row = cursor.fetchone()
        conn.close()

        if row and check_password_hash(row[2], password):
            login_user(Usuario(*row))
            return redirect(url_for('inicio'))

        flash('Usuario o contraseña incorrectos.', 'error')
        return redirect(url_for('login'))

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Sesión cerrada correctamente.', 'success')
    return redirect(url_for('login'))


# ----------------------------------------------------------------------
# Dashboard principal
# ----------------------------------------------------------------------
@app.route('/')
@login_required
def inicio():
    hoy = date.today()
    dia_semana = hoy.weekday()  # 0=Lunes, 6=Domingo
    rutina_hoy = RUTINAS[dia_semana]
    fecha_str = hoy.isoformat()

    # Obtener estados de hábitos de hoy para este usuario
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT habito, completado FROM habitos_diarios WHERE user_id=? AND fecha=?",
        (current_user.id, fecha_str)
    )
    rows = cursor.fetchall()
    conn.close()

    habitos_estado = {h: False for h in HABITOS}
    for habito, completado in rows:
        if habito in habitos_estado:
            habitos_estado[habito] = bool(completado)

    completados = sum(1 for v in habitos_estado.values() if v)
    porcentaje = int((completados / len(HABITOS)) * 100)

    dias_nombres = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
    nombre_dia = dias_nombres[dia_semana]

    return render_template(
        'index.html',
        rutina=rutina_hoy,
        habitos=HABITOS,
        habitos_estado=habitos_estado,
        fecha=fecha_str,
        nombre_dia=nombre_dia,
        completados=completados,
        total_habitos=len(HABITOS),
        porcentaje=porcentaje,
        username=current_user.username,
    )


# ----------------------------------------------------------------------
# API: guardar estado de un hábito (AJAX)
# ----------------------------------------------------------------------
@app.route('/habito/toggle', methods=['POST'])
@login_required
def toggle_habito():
    data = request.get_json()
    habito = data.get('habito')
    completado = data.get('completado', False)
    fecha = date.today().isoformat()

    if habito not in HABITOS:
        return jsonify({'error': 'Hábito inválido'}), 400

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO habitos_diarios (user_id, fecha, habito, completado)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(user_id, fecha, habito)
        DO UPDATE SET completado=excluded.completado
    ''', (current_user.id, fecha, habito, int(completado)))
    conn.commit()
    conn.close()

    return jsonify({'ok': True, 'habito': habito, 'completado': completado})


# ----------------------------------------------------------------------
# Reiniciar hábitos del día
# ----------------------------------------------------------------------
@app.route('/habitos/reset', methods=['POST'])
@login_required
def reset_habitos():
    fecha = date.today().isoformat()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM habitos_diarios WHERE user_id=? AND fecha=?",
        (current_user.id, fecha)
    )
    conn.commit()
    conn.close()
    flash('Progreso del día reiniciado.', 'success')
    return redirect(url_for('inicio'))


if __name__ == '__main__':
    app.run(debug=True)
