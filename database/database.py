try:
    import pymysql
    pymysql.install_as_MySQLdb()
except Exception:
    pass

from flask_mysqldb import MySQL

mysql = MySQL()


def init_db(app):
    """Initialize MySQL with the Flask application."""
    mysql.init_app(app)


def get_db():
    """Return a database connection."""
    return mysql.connection