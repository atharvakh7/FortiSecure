from app.models import TrafficLog
from datetime import datetime
import re

class BotDetector:
    def __init__(self):
        self.bot_user_agents = [
            r"curl", r"wget", r"python-requests", r"scrapy", r"bot", r"crawler", r"spider"
        ]

    def check_bot(self, log_entry):
        """
        Basic heuristic checks for bot-like behavior.
        """
        score = 0.0
        reasons = []

        # 1. User Agent Check
        ua = log_entry.get('user_agent', '').lower()
        if not ua:
            score += 0.5
            reasons.append("Missing User-Agent")
        else:
            for pattern in self.bot_user_agents:
                if re.search(pattern, ua):
                    score += 0.8
                    reasons.append(f"Suspicious User-Agent: {pattern}")
                    break
        
        # 2. Payload Consistency (if available in context, simplistic here)
        # (Real bot detection would track sessions, but we keep it stateless-ish for this module)

        return {
            'is_bot': score > 0.5,
            'bot_score': score,
            'reasons': reasons
        }

bot_detector = BotDetector()
