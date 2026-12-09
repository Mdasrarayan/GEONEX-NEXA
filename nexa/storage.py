
import json
from pathlib import Path
from datetime import datetime
from uuid import uuid4

ROOT=Path(__file__).resolve().parent.parent
DATA=ROOT/"data"
DATA.mkdir(exist_ok=True)
TICKETS=DATA/"tickets.json"
ORDERS=DATA/"orders.json"

def _read(path,default):
    if not path.exists():
        path.write_text(json.dumps(default,indent=2),encoding="utf-8")
    try: return json.loads(path.read_text(encoding="utf-8"))
    except Exception: return default

def load_tickets(): return _read(TICKETS,[])
def save_ticket(ticket):
    items=load_tickets()
    if not any(x["ticket_id"]==ticket["ticket_id"] for x in items):
        items.append(ticket)
        TICKETS.write_text(json.dumps(items,indent=2),encoding="utf-8")
def load_orders(): return _read(ORDERS,[])
def find_order(order_id):
    return next((x for x in load_orders() if x["order_id"].upper()==order_id.upper()),None)
def make_ticket(issue,priority,reason):
    items=load_tickets()
    number=1001+len(items)
    return {
        "ticket_id":f"NEXA-{number}",
        "issue":issue,
        "summary":issue[:180],
        "priority":priority,
        "status":"Open",
        "reason":reason,
        "assigned_to":"Human Support Queue",
        "created_at":datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
def get_metrics():
    items=load_tickets()
    return {
        "total_tickets":len(items),
        "open_tickets":sum(1 for x in items if x.get("status")=="Open"),
        "high_priority":sum(1 for x in items if x.get("priority")=="High")
    }
