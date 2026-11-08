from typing import Optional, List
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from app.database import get_db

router = APIRouter(prefix="/customers", tags=["Clientes & Contactos"])

class CustomerCreate(BaseModel):
    nit: str
    company_name: str
    commercial_name: Optional[str] = None
    contact_name: Optional[str] = None
    contact_role: Optional[str] = None
    sector: Optional[str] = None
    status: Optional[str] = "PROSPECTO"
    customer_type: Optional[str] = "EMPRESA"
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    department: Optional[str] = None
    assigned_user: Optional[str] = None
    observations: Optional[str] = None

class CustomerUpdate(BaseModel):
    nit: Optional[str] = None
    company_name: Optional[str] = None
    commercial_name: Optional[str] = None
    contact_name: Optional[str] = None
    contact_role: Optional[str] = None
    sector: Optional[str] = None
    status: Optional[str] = None
    customer_type: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    department: Optional[str] = None
    assigned_user: Optional[str] = None
    observations: Optional[str] = None

class ContactCreate(BaseModel):
    customer_nit: str
    name: str
    role: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    is_priority: Optional[bool] = False
    notes: Optional[str] = None

@router.get("")
def list_customers(status: Optional[str] = None, search: Optional[str] = None, limit: int = 500, offset: int = 0):
    with get_db() as db:
        with db.cursor() as cur:
            query = "SELECT * FROM customers WHERE 1=1"
            params = []
            if status:
                query += " AND status = %s"
                params.append(status)
            if search:
                query += " AND (company_name ILIKE %s OR nit ILIKE %s)"
                params.extend([f"%{search}%", f"%{search}%"])
            query += " ORDER BY company_name LIMIT %s OFFSET %s"
            params.extend([limit, offset])
            cur.execute(query, params)
            return cur.fetchall()

@router.post("")
def create_customer(data: CustomerCreate):
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("SELECT nit FROM customers WHERE nit = %s", (data.nit,))
            if cur.fetchone():
                raise HTTPException(status_code=400, detail="El cliente ya existe.")
            cur.execute("""
                INSERT INTO customers (nit, company_name, commercial_name, contact_name, contact_role, sector, status, customer_type, email, phone, address, city, department, assigned_user, observations)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING *;
            """, (data.nit, data.company_name, data.commercial_name, data.contact_name, data.contact_role, data.sector, data.status, data.customer_type, data.email, data.phone, data.address, data.city, data.department, data.assigned_user, data.observations))
            db.commit()
            return cur.fetchone()

@router.get("/{nit}")
def get_customer_detail(nit: str):
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("SELECT * FROM customers WHERE nit = %s", (nit,))
            cust = cur.fetchone()
            if not cust:
                raise HTTPException(status_code=404, detail="Cliente no encontrado.")
            cur.execute("SELECT * FROM contacts WHERE customer_nit = %s ORDER BY id", (nit,))
            contacts = cur.fetchall()
            cur.execute("SELECT * FROM proposals WHERE customer_nit = %s ORDER BY created_at DESC", (nit,))
            proposals = cur.fetchall()
            cur.execute("SELECT * FROM commercial_logs WHERE customer_nit = %s ORDER BY occurred_at DESC", (nit,))
            logs = cur.fetchall()
            res = dict(cust)
            res.update({
                "customer": cust,
                "contacts": contacts,
                "proposals": proposals,
                "logs": logs
            })
            return res

@router.put("/{nit}")
def update_customer(nit: str, data: CustomerUpdate):
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("SELECT * FROM customers WHERE nit = %s", (nit,))
            existing = cur.fetchone()
            if not existing:
                raise HTTPException(status_code=404, detail="Cliente no encontrado.")
            
            new_nit = data.nit.strip() if data.nit and data.nit.strip() else nit
            final_comm_name = data.commercial_name if data.commercial_name is not None else existing.get("commercial_name")
            final_contact_name = data.contact_name if data.contact_name is not None else existing.get("contact_name")
            final_contact_role = data.contact_role if data.contact_role is not None else existing.get("contact_role")
            final_phone = data.phone if data.phone is not None else existing.get("phone")
            final_email = data.email if data.email is not None else existing.get("email")
            final_dept = data.department if data.department is not None else existing.get("department")
            final_assigned_user = data.assigned_user if data.assigned_user is not None else existing.get("assigned_user")
            
            cur.execute("""
                UPDATE customers
                SET nit = %s,
                    company_name = COALESCE(%s, company_name),
                    commercial_name = %s,
                    contact_name = %s,
                    contact_role = %s,
                    sector = COALESCE(%s, sector),
                    status = COALESCE(%s, status),
                    customer_type = COALESCE(%s, customer_type),
                    email = %s,
                    phone = %s,
                    address = COALESCE(%s, address),
                    city = COALESCE(%s, city),
                    department = %s,
                    assigned_user = %s,
                    observations = COALESCE(%s, observations),
                    updated_at = NOW()
                WHERE nit = %s
                RETURNING *;
            """, (
                new_nit,
                data.company_name, final_comm_name, final_contact_name, final_contact_role,
                data.sector, data.status, data.customer_type,
                final_email, final_phone, data.address, data.city, final_dept, final_assigned_user,
                data.observations,
                nit
            ))
            updated = cur.fetchone()
            if data.company_name:
                cur.execute("UPDATE proposals SET client_name = %s WHERE customer_nit = %s", (data.company_name, new_nit))
            if final_assigned_user:
                # Also synchronize salesperson display in proposals if linked
                cur.execute("UPDATE proposals SET assigned_salesperson = %s WHERE customer_nit = %s", (final_assigned_user, new_nit))
            db.commit()
            return dict(updated) if updated else {}

@router.post("/contacts")
def add_contact(data: ContactCreate):
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("""
                INSERT INTO contacts (customer_nit, name, role, email, phone, is_priority, notes)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING *;
            """, (data.customer_nit, data.name, data.role, data.email, data.phone, data.is_priority, data.notes))
            db.commit()
            return cur.fetchone()
