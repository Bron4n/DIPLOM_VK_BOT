from datetime import datetime

def get_current_month():
    return datetime.now().strftime("%Y-%m")