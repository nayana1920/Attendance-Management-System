import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
SECRET_KEY = "change-this-secret-key"
DATABASE = os.path.join(BASE_DIR, "attendance.db")
DEBUG = True