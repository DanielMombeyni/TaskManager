from setuptools import setup, find_packages
import os

# مسیر پایه پروژه
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

setup(
    name="taskmanager",
    version="0.1.0",
    description="A real-time system monitoring and resource management dashboard",
    author="Your Name",
    author_email="your.email@example.com",
    license="MIT",
    packages=find_packages(),
    include_package_data=True,
    package_data={
        "taskmanager": [
            "templates/*",
            "static/*",
            "static/css/*",
            "static/js/*",
            "app.ico",
        ]
    },
    install_requires=[
        "flask>=2.0.0",
        "flask-socketio>=5.0.0",
        "flaskwebgui>=0.3.0",
        "psutil>=5.9.0",
        "eventlet>=0.30.0",
        "psutil==6.1.1",
        "setuptools==80.9.0",
        "GPUtil==1.4.0",
    ],
    entry_points={
        "console_scripts": [
            "taskmanager=app:main",
        ]
    },
    python_requires=">=3.6",
)
