from flask import Blueprint, request, jsonify
from sqlalchemy import func
from extension import db
from models.token_model import Token
from models.patient import Patient
from models.department import Department

from services.queue_manager import get_next_patient
from services.helpers import token_to_dict
from services.analytics import calculate_statistics
from services.ml_engine import predict_wait_time
from services.notification_engine import notify_if_near_turn






token_bp=Blueprint("token",__name__,url_prefix="/token")

@token_bp.route("/genrate", methods=["POST"])
def generate_token():
    data = request.get_json()
    
    if not data or not data.get("patient_id") or not data.get("department_id"):
        return jsonify({
            "error": "patient_id and department_id are required"
        }), 400
        
    patient_id = data['patient_id']
    department_id = data['department_id']
    
    patient = db.session.get(Patient, patient_id)
    if not patient:
        return jsonify({"error": "Patient not found"}), 404
    
    department = db.session.get(Department, department_id)
    if not department:
        return jsonify({"error": "Department not found"}), 404
    
    last_token_number = db.session.query(func.max(Token.token_number))\
        .filter_by(department_id=department_id).scalar()

    if last_token_number is None:
        next_token_number = 1
    else:
        next_token_number = last_token_number + 1

    
    status = data.get("status", "WAITING")

    new_token = Token(
        token_number=next_token_number,
        patient_id=patient_id,
        department_id=department_id,
        status=status
    )

    db.session.add(new_token)
    db.session.commit()

    return jsonify({
        "message": "Token generated successfully",
        "token_number": new_token.token_number,
        "token_id": new_token.id,
        "status": new_token.status
    }), 201

    
#  View Queue for a Department
@token_bp.route("/queue/<int:department_id>", methods=["GET"])
def department_queue(department_id):

    tokens = db.session.query(Token).filter_by(
        department_id=department_id,
        status="WAITING"
    ).order_by(Token.token_number).all()

    doctors = 2  # change later if needed

    queue_data = []

    for index, t in enumerate(tokens):

        estimated = predict_wait_time(index, doctors)

        queue_data.append({
            "token_id": t.id,
            "token_number": t.token_number,
            "patient_id": t.patient_id,
            "status": t.status,
            "estimated_time": estimated
        })

    return jsonify(queue_data)

    
@token_bp.route("/next/<int:department_id>", methods=["GET"])
def get_next_token(department_id):
    tokens = db.session.query(Token).filter_by(
        department_id=department_id,
        status="WAITING"
    ).all()

    patient_list = [token_to_dict(t) for t in tokens]

    next_patient = get_next_patient(patient_list)

    if not next_patient:
        return {"message": "No patients in queue"}, 200

    return next_patient

@token_bp.route("/analytics/<int:department_id>", methods=["GET"])
def department_analytics(department_id):
    tokens = db.session.query(Token).filter_by(
        department_id=department_id
    ).all()

    data = [{
        "status": t.status.lower(),
        "priority": 2 if t.status == "EMERGENCY" else 1
    } for t in tokens]

    stats = calculate_statistics(data)
    return stats

@token_bp.route("/predict/<int:department_id>", methods=["GET"])
def predict_wait(department_id):
    waiting = db.session.query(Token).filter_by(
        department_id=department_id,
        status="WAITING"
    ).count()

    predicted = predict_wait_time(waiting * 5, doctors=2)

    return {
        "estimated_wait_minutes": predicted
    }

#mark as completed
@token_bp.route("/complete/<int:token_id>", methods=["PUT"])
def complete_token(token_id):

    token = db.session.get(Token, token_id)

    if not token:
        return jsonify({"error": "Token not found"}), 404

    department_id = token.department_id

    # 1️⃣ Mark as served
    token.status = "SERVED"
    db.session.commit()

    # 2️⃣ Get updated waiting queue
    tokens = db.session.query(Token).filter_by(
        department_id=department_id,
        status="WAITING"
    ).order_by(Token.token_number).all()

    # 3️⃣ Convert to dictionary format expected by notify_if_near_turn()
    patients_list = []

    for t in tokens:
        patient = db.session.get(Patient, t.patient_id)

        patients_list.append({
            "name": patient.name,
            "phone": patient.phone,
            "status": t.status.lower()
        })

    # 4️⃣ Call notification system
    notify_if_near_turn(patients_list)

    return jsonify({"message": "Token marked as completed"})

