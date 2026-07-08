from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session

# 1. Cấu hình Database chuyển sang cơ sở dữ liệu shop_db
DATABASE_URL = "mysql+pymysql://root:password@localhost:3306/shop_db"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)
Base = declarative_base()

# 2. Định nghĩa Model đại diện cho bảng customers
class CustomerModel(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(255), nullable=False)
    phone = Column(String(20), nullable=False)
    address = Column(String(255), nullable=False)

# 3. Định nghĩa Pydantic Schema nhận dữ liệu từ Client
class CustomerUpdate(BaseModel):
    full_name: str
    phone: str
    address: str

app = FastAPI()

# 4. Yêu cầu 5.1: Tạo hàm Dependency quản lý vòng đời Session an toàn
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()  # Đảm bảo kết nối luôn đóng giải phóng tài nguyên hệ thống

# 5. Yêu cầu 5.2: Sửa API cập nhật khách hàng chuẩn RESTful
@app.put("/customers/{customer_id}", status_code=status.HTTP_200_OK)
def update_customer(
    customer_id: int, 
    customer_update: CustomerUpdate, 
    db: Session = Depends(get_db)  # Nhận db thông qua Depends(get_db)
):
    # Tìm khách hàng trong database theo id
    customer = db.query(CustomerModel).filter(
        CustomerModel.id == customer_id
    ).first()

    # Nếu không tìm thấy khách hàng, trả về lỗi 404 Not Found đúng chuẩn
    if customer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Customer not found"
        )

    # Cập nhật dữ liệu mới từ client vào bản ghi cũ
    customer.full_name = customer_update.full_name
    customer.phone = customer_update.phone
    customer.address = customer_update.address

    # Lưu thay đổi thật vào MySQL và làm mới dữ liệu object
    db.commit()
    db.refresh(customer)

    # Trả về kết quả thông tin khách hàng sau khi cập nhật thành công
    return {
        "message": "Customer updated successfully",
        "data": {
            "id": customer.id,
            "full_name": customer.full_name,
            "phone": customer.phone,
            "address": customer.address
        }
    }