from datetime import datetime
from app import db

class TrafficLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ip_address = db.Column(db.String(50), nullable=False)
    endpoint = db.Column(db.String(200), nullable=False)
    method = db.Column(db.String(10), nullable=False)
    timestamp = db.Column(db.DateTime, index=True, default=datetime.utcnow)
    payload_size = db.Column(db.Integer, default=0)
    user_agent = db.Column(db.String(255))
    
    def __repr__(self):
        return f'<TrafficLog {self.ip_address} -> {self.endpoint}>'

class AttackLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, index=True, default=datetime.utcnow)
    attack_type = db.Column(db.String(50), nullable=False)
    severity = db.Column(db.Float, default=0.0)
    source_ip = db.Column(db.String(50))
    details = db.Column(db.Text)

    def __repr__(self):
        return f'<AttackLog {self.attack_type} severity={self.severity}>'
        
class BlockedIP(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ip_address = db.Column(db.String(50), unique=True, nullable=False)
    blocked_at = db.Column(db.DateTime, default=datetime.utcnow)
    reason = db.Column(db.String(200))

    def __repr__(self):
        return f'<BlockedIP {self.ip_address}>'
