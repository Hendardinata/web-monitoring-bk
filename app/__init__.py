from flask import Flask
from app.utils.db import init_db

def create_app():
    app = Flask(__name__)
    app.config.from_object("config.Config")

    # init database
    init_db(app)

    # register blueprints
    from app.routes.student_routes import student_bp
    app.register_blueprint(student_bp)
    
    from app.routes.case_routes import case_bp
    app.register_blueprint(case_bp)

    from app.routes.counseling_routes import counseling_bp
    app.register_blueprint(counseling_bp)
    
    from app.routes.category_routes import category_bp
    app.register_blueprint(category_bp)
    
    from app.routes.dashboard_routes import dashboard_bp
    app.register_blueprint(dashboard_bp)
    
    from app.routes.point_routes import point_bp
    app.register_blueprint(point_bp)
    
    from app.routes.email_routes import email_bp
    app.register_blueprint(email_bp)
    
    from app.routes.document_routes import document_bp
    app.register_blueprint(document_bp)
    
    from app.routes.ml_routes import ml_bp
    app.register_blueprint(ml_bp)
    
    return app