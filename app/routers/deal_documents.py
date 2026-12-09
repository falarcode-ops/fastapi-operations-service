from typing import Any, Dict
from fastapi import APIRouter, HTTPException, Response
from app.database import get_db
from app.routers.commercial_offers import _lookup_customer
from app.services.deal_documents_service import (
    DOC_TYPES,
    get_all_deal_docs,
    load_saved_doc,
    reset_deal_doc,
    save_deal_doc,
)
from app.services.nda_pdf_generator import generate_nda_pdf

router = APIRouter(tags=["Editor de Documentos Contractuales CORALIS-PS"])


def _load_deal_context(cur, proposal_id: int):
    cur.execute("SELECT * FROM proposals WHERE id = %s;", (proposal_id,))
    prop = cur.fetchone()
    if not prop:
        raise HTTPException(status_code=404, detail="Propuesta o contrato no encontrado.")
    cust = _lookup_customer(cur, prop["customer_nit"])
    cur.execute("SELECT key, value FROM system_config;")
    cfg = {r["key"]: r["value"] for r in cur.fetchall()}
    return dict(prop), cust, cfg


@router.get("/v1/sgsst/commercial/deals/{proposal_id}/documents")
@router.get("/sgsst/commercial/deals/{proposal_id}/documents")
@router.get("/v1/commercial/deals/{proposal_id}/documents")
def get_deal_documents_endpoint(proposal_id: int):
    with get_db() as db:
        with db.cursor() as cur:
            prop, cust, cfg = _load_deal_context(cur, proposal_id)
            docs = get_all_deal_docs(cur, proposal_id, prop, cust, cfg)
            db.commit()
            return {"proposal_id": proposal_id, "proposal_number": prop.get("proposal_number"), "documents": docs}


@router.put("/v1/sgsst/commercial/deals/{proposal_id}/documents/{doc_type}")
@router.put("/sgsst/commercial/deals/{proposal_id}/documents/{doc_type}")
@router.put("/v1/commercial/deals/{proposal_id}/documents/{doc_type}")
def update_deal_document_endpoint(proposal_id: int, doc_type: str, payload: Dict[str, Any]):
    dtype = doc_type.upper().strip()
    if dtype not in DOC_TYPES:
        raise HTTPException(status_code=400, detail=f"Tipo de documento inválido. Use: {', '.join(DOC_TYPES)}")
    with get_db() as db:
        with db.cursor() as cur:
            _load_deal_context(cur, proposal_id)
            save_deal_doc(cur, proposal_id, dtype, payload)
            db.commit()
            return {"status": "ok", "proposal_id": proposal_id, "doc_type": dtype}


@router.delete("/v1/sgsst/commercial/deals/{proposal_id}/documents/{doc_type}")
@router.delete("/sgsst/commercial/deals/{proposal_id}/documents/{doc_type}")
@router.delete("/v1/commercial/deals/{proposal_id}/documents/{doc_type}")
def reset_deal_document_endpoint(proposal_id: int, doc_type: str):
    dtype = doc_type.upper().strip()
    if dtype not in DOC_TYPES:
        raise HTTPException(status_code=400, detail="Tipo de documento inválido.")
    with get_db() as db:
        with db.cursor() as cur:
            _load_deal_context(cur, proposal_id)
            reset_deal_doc(cur, proposal_id, dtype)
            db.commit()
            return {"status": "reset", "proposal_id": proposal_id, "doc_type": dtype}


@router.get("/v1/sgsst/commercial/contracts/{contract_id}/nda-pdf")
@router.get("/sgsst/commercial/contracts/{contract_id}/nda-pdf")
@router.get("/v1/commercial/contracts/{contract_id}/nda-pdf")
def download_nda_pdf_endpoint(contract_id: int):
    with get_db() as db:
        with db.cursor() as cur:
            prop, cust, cfg = _load_deal_context(cur, contract_id)
            override = load_saved_doc(cur, contract_id, "NDA")
            db.commit()
            pdf_bytes = generate_nda_pdf(prop, cust, cfg, doc_override=override)
            return Response(
                content=pdf_bytes,
                media_type="application/pdf",
                headers={"Content-Disposition": f"inline; filename=Acuerdo_NDA_CTR_{prop['proposal_number']}.pdf"},
            )
