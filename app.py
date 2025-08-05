from flask import Flask, render_template, jsonify, request, send_from_directory
from flask_socketio import SocketIO
from flaskwebgui import FlaskUI
from datetime import datetime
import time
from threading import Lock
from config import Config
from monitor import ProcessMonitor, SystemMonitor, NetworkMonitor, GPUMonitor
import logging
from logging.handlers import RotatingFileHandler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        RotatingFileHandler('app.log', maxBytes=10_000_000, backupCount=5)
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder="static")
app.config.from_object(Config)
socketio = SocketIO(app)  # Remove async_mode to auto-detect
ui = FlaskUI(
    app=app,
    socketio=socketio,
    server="flask_socketio",
    width=1000,
    height=800
)

thread = None
thread_lock = Lock()

# Initialize monitors
try:
    process_monitor = ProcessMonitor(max_processes=Config.MAX_PROCESSES)
    system_monitor = SystemMonitor()
    network_monitor = NetworkMonitor()
    gpu_monitor = GPUMonitor()
    logger.info("Initialized all monitors successfully")
except Exception as e:
    logger.error("Failed to initialize monitors: %s", str(e))
    raise

def background_thread():
    logger.info("Starting background thread")
    while True:
        try:
            system_stats = {
                "cpu": system_monitor.get_cpu_stats(),
                "memory": system_monitor.get_memory_stats(),
                "swap": system_monitor.get_swap_stats(),
                "network": network_monitor.get_network_stats(),
                "gpu": gpu_monitor.get_gpu_stats(),
            }

            processes = process_monitor.sort_processes(
                process_monitor.get_processes(),
                sort_column=Config.DEFAULT_SORT_COLUMN,
                descending=Config.DEFAULT_SORT_DESC,
            )

            # Enforce process limits
            process_monitor.enforce_limits()

            data = {
                "system": system_stats,
                "processes": processes[: Config.MAX_PROCESSES],
                "time": datetime.now().strftime("%H:%M:%S"),
            }

            socketio.emit("update_data", data)
            logger.debug("Emitted update_data: %s", data)
            time.sleep(Config.REFRESH_INTERVAL)
        except Exception as e:
            logger.error("Error in background thread: %s", str(e))

@app.route("/")
def index():
    logger.info("Serving index page")
    return render_template("index.html")

@app.route("/set_limit", methods=["POST"])
def set_limit():
    try:
        data = request.get_json()
        pid = int(data["pid"])
        limit_type = data["limit_type"]
        limit_value = float(data["limit_value"])

        valid_types = ["cpu", "mem", "gpu", "net"]
        if limit_type not in valid_types:
            logger.warning("Invalid limit type: %s for PID %s", limit_type, pid)
            return (
                jsonify(
                    {
                        "status": "error",
                        "message": f"Invalid limit type. Must be one of: {', '.join(valid_types)}",
                    }
                ),
                400,
            )

        process_monitor.set_process_limit(pid, limit_type, limit_value)
        logger.info("Set %s limit for PID %s to %s%%", limit_type, pid, limit_value)
        return jsonify(
            {
                "status": "success",
                "message": f"Set {limit_type} limit for PID {pid} to {limit_value}%",
            }
        )
    except (KeyError, ValueError) as e:
        logger.error("Error setting limit: %s", str(e))
        return jsonify({"status": "error", "message": f"Invalid request: {str(e)}"}), 400

@app.route("/remove_limit", methods=["POST"])
def remove_limit():
    try:
        data = request.get_json()
        pid = int(data["pid"])
        limit_type = data.get("limit_type")

        process_monitor.remove_process_limit(pid, limit_type)
        message = f"Removed {limit_type if limit_type else 'all'} limit(s) for PID {pid}"
        logger.info(message)
        return jsonify({"status": "success", "message": message})
    except ValueError as e:
        logger.error("Error removing limit for PID %s: %s", pid, str(e))
        return jsonify({"status": "error", "message": str(e)}), 400
    except (KeyError, ValueError) as e:
        logger.error("Invalid request for remove_limit: %s", str(e))
        return jsonify({"status": "error", "message": f"Invalid request: {str(e)}"}), 400

@app.route("/static/<path:path>")
def send_static(path):
    logger.debug("Serving static file: %s", path)
    return send_from_directory("static", path)

@socketio.on("connect")
def handle_connect():
    global thread
    logger.info("Client connected")

    with thread_lock:
        if thread is None:
            thread = socketio.start_background_task(background_thread)

@socketio.on("disconnect")
def handle_disconnect():
    logger.info("Client disconnected")

if __name__ == "__main__":
    logger.info("Starting Flask-SocketIO desktop application")
    try:
        ui.run()
    except Exception as e:
        logger.error("Failed to start FlaskUI: %s", str(e))
        raise