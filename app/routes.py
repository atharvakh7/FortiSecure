from flask import Blueprint, jsonify, request, render_template
from app import db
from app.models import TrafficLog, AttackLog, BlockedIP
from datetime import datetime, timedelta
from app.features import FeatureExtractor
from app.ml_engine.engine import ml_engine
from app.bot_detection import bot_detector

bp = Blueprint('main', __name__)
extractor = FeatureExtractor()

@bp.route('/')
def index():
    return render_template('index.html')

@bp.route('/api/traffic', methods=['POST'])
def ingest_traffic():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    # Check if batch (list) or single item
    items = data if isinstance(data, list) else [data]
    
    saved_count = 0
    detected_attacks = 0
    
    for item in items:
        timestamp = datetime.fromisoformat(item['timestamp']) if 'timestamp' in item else datetime.utcnow()
        ip = item.get('ip_address')
        
        # 0. Check if IP is already blocked
        if BlockedIP.query.filter_by(ip_address=ip).first():
            # In a real system, we'd drop here. For simulation, we assume it went through or we log it as blocked traffic.
            pass

        # 1. Save Log
        log = TrafficLog(
            ip_address=ip,
            endpoint=item.get('endpoint'),
            method=item.get('method'),
            payload_size=item.get('payload_size', 0),
            user_agent=item.get('user_agent', ''),
            timestamp=timestamp
        )
        db.session.add(log)
        saved_count += 1
        
        # 2. Bot Detection (Heuristic)
        bot_res = bot_detector.check_bot(item)
        if bot_res['is_bot']:
            # Log bot attack
             # Only log if we haven't recently logged one for this IP to avoid spamming AttackLog
             # For simplicity, we just log it.
            attack_log = AttackLog(
                timestamp=timestamp,
                attack_type="Bot-Suspicion",
                severity=bot_res['bot_score'],
                source_ip=ip,
                details=f"Reasons: {', '.join(bot_res['reasons'])}"
            )
            db.session.add(attack_log)

    db.session.commit()

    # 3. Real-time Analysis (Batch or Single)
    # Trigger analysis for unique IPs involved in this batch
    unique_ips = set(item.get('ip_address') for item in items if item.get('ip_address'))
    
    for ip in unique_ips:
        features = extractor.extract_features(ip, window_seconds=60)
        if features:
            # Predict
            result = ml_engine.predict(features)
            
            if result['is_ddos'] or result['is_anomaly']:
                detected_attacks += 1
                attack_type = "DDoS-attack" if result['is_ddos'] else "Anomaly"
                severity = result['attack_probability'] if result['is_ddos'] else abs(result['anomaly_score'])
                
                # Check for existing recent alert to avoid duplicates
                recent = AttackLog.query.filter(
                    AttackLog.source_ip == ip,
                    AttackLog.timestamp > datetime.utcnow() - timedelta(seconds=10)
                ).first()
                
                if not recent:
                    attack = AttackLog(
                        timestamp=datetime.utcnow(),
                        attack_type=attack_type,
                        severity=float(severity),
                        source_ip=ip,
                        details=f"Prob: {result['attack_probability']:.2f}, Anom: {result['anomaly_score']:.2f}"
                    )
                    db.session.add(attack)
                    
                    # Auto-Mitigation (Simulated)
                    if result['is_ddos'] and result['attack_probability'] > 0.9:
                        existing_block = BlockedIP.query.filter_by(ip_address=ip).first()
                        if not existing_block:
                            block = BlockedIP(ip_address=ip, reason="Auto-mitigation: High Confidence DDoS")
                            db.session.add(block)

    db.session.commit()
    
    return jsonify({
        "message": f"Ingested {saved_count} logs", 
        "attacks_detected": detected_attacks,
        "status": "success"
    }), 201

@bp.route('/api/alerts', methods=['GET'])
def get_alerts():
    limit = request.args.get('limit', 20)
    alerts = AttackLog.query.order_by(AttackLog.timestamp.desc()).limit(limit).all()
    return jsonify([{
        'id': a.id,
        'timestamp': a.timestamp.isoformat(),
        'attack_type': a.attack_type,
        'severity': a.severity,
        'source_ip': a.source_ip,
        'details': a.details
    } for a in alerts])

@bp.route('/api/blocked', methods=['GET'])
def get_blocked():
    blocked = BlockedIP.query.all()
    return jsonify([{
        'ip_address': b.ip_address,
        'blocked_at': b.blocked_at.isoformat(),
        'reason': b.reason
    } for b in blocked])

@bp.route('/api/mitigate', methods=['POST'])
def mitigate_action():
    data = request.get_json()
    action = data.get('action')
    ip = data.get('ip_address')
    
    if action == 'block' and ip:
        if not BlockedIP.query.filter_by(ip_address=ip).first():
            block = BlockedIP(ip_address=ip, reason="Manual Block")
            db.session.add(block)
            db.session.commit()
            return jsonify({"status": "blocked", "ip": ip})
        return jsonify({"status": "already_blocked", "ip": ip})
        
    elif action == 'unblock' and ip:
        block = BlockedIP.query.filter_by(ip_address=ip).first()
        if block:
            db.session.delete(block)
            db.session.commit()
            return jsonify({"status": "unblocked", "ip": ip})
        return jsonify({"status": "not_found", "ip": ip})

    return jsonify({"error": "Invalid action"}), 400

@bp.route('/api/dashboard_stats', methods=['GET'])
def dashboard_stats():
    # Helper for dashboard visualization
    total_reqs = TrafficLog.query.count()
    total_attacks = AttackLog.query.count()
    blocked_count = BlockedIP.query.count()
    
    # Get requests per minute (last 30 mins) - simplified
    # In production, use improved SQL queries
    
    return jsonify({
        "total_requests": total_reqs,
        "total_attacks": total_attacks,
        "blocked_ips": blocked_count
    })
