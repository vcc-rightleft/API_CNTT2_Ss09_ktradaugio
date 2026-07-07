from fastapi import FastAPI, HTTPException
from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

class Tickets(BaseModel):
    id: Optional[int] = None
    movie_name: str = Field(..., examples=['Minion'])
    room_code: str = Field(..., examples=['IMAX-02'])
    quantity: int = Field(..., gt=0, le=10)

tickets_db = [
    {"id": 1, "movie_name": "Doctor Strange 3", "room_code": "IMAX-01", "quantity": 2, "status": "confirmed", "created_at": "2026-07-01T19:00:00Z"},
    {"id": 2, "movie_name": "Avatar 3", "room_code": "PREMIUM-02", "quantity": 1, "status": "confirmed", "created_at": "2026-07-01T20:15:00Z"}
]

@app.get('/tickets')
def get_ticket():
    return {
        'StatusCode': 200,
        'message': 'Lấy danh sách vé thành công',
        'data': tickets_db,
        'error': None,
        'timestamp': datetime.now().isoformat(),
        'path': '/tickets'
    }

@app.post('/tickets')
def add_ticket(new_ticket: Tickets):
    ticket_dict = new_ticket.model_dump()
    
    for ticket in tickets_db:
        if ticket_dict['movie_name'] == ticket['movie_name'] and ticket_dict['room_code'] == ticket['room_code']:
            raise HTTPException(
                status_code = 400,
                detail={
                    "message": "Lỗi: Vé xem phim tại phòng chiếu này đã được đặt!",
                    "data": None,
                    "error": "ERR-CINE-01: Ticket conflict for movie and room combination.",
                    "timestamp": datetime.now().isoformat(),
                    "path": "/tickets"
                }
            )
            
    new_id = max([ticket["id"] for ticket in tickets_db], default=0) + 1
    ticket_dict['id'] = new_id
    ticket_dict['status'] = "confirmed"
    ticket_dict['created_at'] = datetime.now().isoformat()
    
    tickets_db.append(ticket_dict)
    
    return {
        "statusCode": 201,
        "message": "Đặt vé thành công!",
        "data": ticket_dict,
        "error": None,
        "timestamp": datetime.now().isoformat(),
        "path": "/tickets"
    }

@app.delete('/tickets/{ticket_id}')
def del_ticket(ticket_id: int):
    for index, ticket in enumerate(tickets_db):
        if ticket['id'] == ticket_id:
            deleted_ticket = tickets_db.pop(index)
            return {
                "statusCode": 200,
                "message": "Hủy vé thành công!",
                "data": deleted_ticket,
                "error": None,
                "timestamp": datetime.now().isoformat(),
                "path": f"/tickets/{ticket_id}"
            }
            
    raise HTTPException(
        status_code = 404,
        detail={
            "message": "Lỗi: Không tìm thấy mã vé yêu cầu!",
            "data": None,
            "error": "ERR-CINE-02: Ticket ID does not exist.",
            "timestamp": datetime.now().isoformat(),
            "path": f"/tickets/{ticket_id}"
        } 
    )