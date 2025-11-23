import json
import ast
from typing import Any, Dict, Union
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import insert
from sqlalchemy.ext.asyncio import AsyncSession

from session import get_session, Invoice
from mail.client import EmailClient

class InvoiceRequest(BaseModel):
    """Wrapper for flexible invoice data"""
    invoice: Dict[str, Any] = Field(
        ...,
        description="Invoice data as JSON object"
    )
    
    @field_validator('invoice', mode='before')
    @classmethod
    def parse_invoice(cls, v):
        """Parse invoice data from string or dict"""
        if isinstance(v, dict):
            return v
        
        if isinstance(v, str):
            v = v.strip()
            
            if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
                v = v[1:-1]
            
            try:
                parsed = json.loads(v)
                if isinstance(parsed, dict):
                    return parsed
            except json.JSONDecodeError:
                pass
            
            try:
                parsed = ast.literal_eval(v)
                if isinstance(parsed, dict):
                    return parsed
            except (ValueError, SyntaxError):
                pass
            
            raise ValueError(
                "Cannot parse invoice data. The data was sent as a string instead of a JSON object. "
                "Please ensure you're sending the actual JSON object, not a string representation."
            )
        
        raise ValueError(f"Invalid invoice data type: {type(v)}")

    

class InvoiceResponse(BaseModel):
    """Response after saving invoice"""
    status: str = Field(default="success", example="success")
    message: str = Field(default="Invoice data saved successfully.")
    invoice: Dict[str, Any] = Field(..., description="Complete invoice data including ID")



app = FastAPI(
    servers=[
        {
            "url": "https://e50f83315d45.ngrok-free.app", 
            "description": "Production server"
        },
    ],
    title="IBM WatsonX",
    description="A FastAPI application for processing invoices using IBM WatsonX.",
    version="1.0.0",
    openapi_url="/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_tags=None,
)


@app.post(
    "/invoices",
    summary="Save invoice data",
    description="Store invoice data extracted into the database.",
    response_model=InvoiceResponse,
    tags=["Invoices"],
)
async def save_invoice(
    request: InvoiceRequest,
    session: AsyncSession=Depends(get_session),
):
    try:
        invoice_data = request.invoice
        
        if not invoice_data:
            raise HTTPException(
                status_code=400,
                detail="Invoice data cannot be empty"
            )
        
        new_invoice = Invoice(data=invoice_data)
        session.add(new_invoice)
        await session.commit()
        await session.refresh(new_invoice)
        
        result_data = {
            "id": str(new_invoice.id),
            "invoice_number": new_invoice.invoice_number,
            **new_invoice.data
        }
        
        return {
            "status": "success",
            "message": "Invoice data saved successfully.",
            "invoice": result_data
        }
        
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))


@app.post(
    "/notify",
    summary="Send email notification",
    description="Sends an email notification to inform that an invoice has been processed.",
    tags=["Notifications"]
)
async def notify():
    email_client = EmailClient()
    await email_client.send_email(
        recipients=["iwan@radyalabs.com", "rudihartono@radyadigital.com"],
        subject="Invoice Extraction Notification",
        body=f"The invoice has been successfully processed."
    )
    return {
        "status": "success",
        "message": f"Notification email sent for invoice successfully."
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)