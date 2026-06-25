# app.py
import webbrowser, threading, time
from flask import Flask, redirect, url_for
from config import Config
from routes.auth       import auth_bp
from routes.dashboard  import dashboard_bp
from routes.inventory  import inventory_bp
from routes.sales      import sales_bp

app = Flask(__name__)
app.config.from_object(Config)
app.secret_key = Config.SECRET_KEY

# Register blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(inventory_bp)
app.register_blueprint(sales_bp)

@app.route('/')
def root():
    return redirect(url_for('auth.login'))

def open_browser():
    time.sleep(1.5)
    webbrowser.open('http://127.0.0.1:5000')

if __name__ == '__main__':
    threading.Thread(target=open_browser, daemon=True).start()
    app.run(debug=True, port=5000)