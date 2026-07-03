from flask import Flask, redirect, url_for
from flask_login import LoginManager
from bson import ObjectId
from app.utils.db import init_db, get_db
from app.models.user_model import User

def create_app():
    app = Flask(__name__)
    app.config.from_object("config.Config")

    # init database
    init_db(app)

    # setup login manager
    login_manager = LoginManager()
    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "danger"
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        db = get_db()
        user_data = db.users.find_one({"_id": ObjectId(user_id)})
        if user_data:
            role = user_data.get("role", "admin")
            perm_doc = db.permissions.find_one({"role": role})
            permissions = perm_doc.get("menus", []) if perm_doc else []
            return User(user_data, permissions=permissions)
        return None

    # register blueprints
    from app.routes.auth_routes import auth_bp
    app.register_blueprint(auth_bp)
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
    
    from app.routes.audit_routes import audit_bp
    app.register_blueprint(audit_bp)
    
    from app.routes.notification_routes import notification_bp
    app.register_blueprint(notification_bp)
    
    from app.routes.user_routes import user_bp
    app.register_blueprint(user_bp)
    
    from app.routes.class_routes import class_bp
    app.register_blueprint(class_bp)
    
    from app.routes.parent_routes import parent_bp
    app.register_blueprint(parent_bp)
    
    from flask import request
    from flask_login import current_user

    @app.context_processor
    def inject_global_data():
        try:
            if not current_user.is_authenticated:
                return dict(letter_alert_count=0, unread_notif_count=0, counseling_ongoing_count=0, high_risk_count=0, calendar_deadline_count=0)
                
            from app.utils.db import get_db
            from datetime import datetime
            from app.services.document_service import check_deadlines
            
            # Update overdue statuses if needed
            check_deadlines()
            
            db = get_db()
            
            # Letters
            count = db.documents.count_documents({
                "is_active": True,
                "$or": [
                    {"status": "Menunggu Konfirmasi"},
                    {"status": "Melewati Deadline"}
                ]
            })
            
            # Notifications
            notif_count = db.notifications.count_documents({
                "is_read": False,
                "$or": [
                    {"user_id": current_user.id},
                    {"user_id": None}
                ]
            })
            
            # Counseling Ongoing
            c_ongoing = db.counselings.count_documents({"status": "ongoing"})
            
            # High Risk Students
            h_risk = db.students.count_documents({"risk_level": "Risiko Tinggi", "is_active": True})
            
            # Calendar BK (Counseling appointments from today onwards that are ongoing)
            today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
            cal_deadline = db.counselings.count_documents({"status": "ongoing", "date": {"$gte": today}})
            
            # Kategori Pending
            cat_pending = db.pending_categories.count_documents({})
            
            # Cases Open
            open_cases = db.cases.count_documents({"status": "open"})
            
            return dict(letter_alert_count=count, unread_notif_count=notif_count, counseling_ongoing_count=c_ongoing, high_risk_count=h_risk, calendar_deadline_count=cal_deadline, category_pending_count=cat_pending, open_cases_count=open_cases)
        except Exception as e:
            return dict(letter_alert_count=0, unread_notif_count=0, counseling_ongoing_count=0, high_risk_count=0, calendar_deadline_count=0, category_pending_count=0, open_cases_count=0)

    @app.before_request
    def check_valid_login():
        if request.endpoint and request.endpoint.startswith('static'):
            return
        if request.endpoint and request.endpoint.startswith('auth'):
            return
        if not current_user.is_authenticated:
            return redirect(url_for('auth.login'))

    return app