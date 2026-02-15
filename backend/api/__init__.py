"""
Регистрация API blueprints.
"""
from flask import Blueprint


def register_blueprints(app):
    from api.upload import bp as upload_bp
    from api.table import bp as table_bp
    from api.analysis import bp as analysis_bp
    from api.charts import bp as charts_bp
    from api.export import bp as export_bp
    from api.ai import bp as ai_bp
    from api.reset import bp as reset_bp

    app.register_blueprint(upload_bp, url_prefix="/api")
    app.register_blueprint(table_bp, url_prefix="/api")
    app.register_blueprint(analysis_bp, url_prefix="/api")
    app.register_blueprint(charts_bp, url_prefix="/api")
    app.register_blueprint(export_bp, url_prefix="/api")
    app.register_blueprint(ai_bp, url_prefix="/api")
    app.register_blueprint(reset_bp, url_prefix="/api")
