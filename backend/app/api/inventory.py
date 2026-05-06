from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import Response
from sqlmodel import Session, select

from app.core.database import get_session
from app.core.security import get_current_user
from app.models.inventory import Site, Switch
from app.models.user import AppUser
from app.schemas.inventory import InventoryImportResponse, SiteCreate, SiteRead, SwitchCreate, SwitchRead
from app.services.csv_inventory import export_switches_csv, parse_inventory_csv


router = APIRouter(prefix="/inventory", tags=["inventory"])


@router.post("/sites", response_model=SiteRead)
def create_site(
    payload: SiteCreate,
    session: Session = Depends(get_session),
    _: AppUser = Depends(get_current_user),
) -> SiteRead:
    site = Site(name=payload.name, description=payload.description)
    session.add(site)
    session.commit()
    session.refresh(site)
    return SiteRead(id=site.id or 0, name=site.name, description=site.description, switch_count=0)


@router.get("/sites", response_model=list[SiteRead])
def list_sites(
    session: Session = Depends(get_session),
    _: AppUser = Depends(get_current_user),
) -> list[SiteRead]:
    sites = session.exec(select(Site)).all()
    return [
        SiteRead(
            id=site.id or 0,
            name=site.name,
            description=site.description,
            switch_count=len(site.switches),
        )
        for site in sites
    ]


@router.post("/switches", response_model=SwitchRead)
def create_switch(
    payload: SwitchCreate,
    session: Session = Depends(get_session),
    _: AppUser = Depends(get_current_user),
) -> SwitchRead:
    site = session.get(Site, payload.site_id)
    if site is None:
        raise HTTPException(status_code=404, detail="Site not found")
    switch = Switch(
        site_id=payload.site_id,
        name=payload.name,
        host=payload.host,
        description=payload.description,
        enabled=payload.enabled,
    )
    session.add(switch)
    session.commit()
    session.refresh(switch)
    return SwitchRead.model_validate(switch, from_attributes=True)


@router.get("/switches", response_model=list[SwitchRead])
def list_switches(
    session: Session = Depends(get_session),
    _: AppUser = Depends(get_current_user),
) -> list[SwitchRead]:
    switches = session.exec(select(Switch)).all()
    return [SwitchRead.model_validate(switch, from_attributes=True) for switch in switches]


@router.post("/import-csv", response_model=InventoryImportResponse)
async def import_csv(
    request: Request,
    session: Session = Depends(get_session),
    _: AppUser = Depends(get_current_user),
) -> InventoryImportResponse:
    csv_text = (await request.body()).decode("utf-8")
    rows, errors = parse_inventory_csv(csv_text)
    if errors:
        return InventoryImportResponse(created_sites=0, created_switches=0, errors=errors)

    created_sites = 0
    created_switches = 0
    skipped: list[str] = []
    for row in rows:
        site = session.exec(select(Site).where(Site.name == row.site)).first()
        if site is None:
            site = Site(name=row.site)
            session.add(site)
            session.commit()
            session.refresh(site)
            created_sites += 1
        existing = session.exec(
            select(Switch).where(Switch.site_id == site.id, Switch.name == row.name)
        ).first()
        if existing is not None:
            skipped.append(f"{row.site}/{row.name} already exists")
            continue
        session.add(
            Switch(
                site_id=site.id or 0,
                name=row.name,
                host=row.host,
                description=row.description,
                enabled=row.enabled,
            )
        )
        created_switches += 1
    session.commit()
    return InventoryImportResponse(
        created_sites=created_sites, created_switches=created_switches, errors=skipped
    )


@router.get("/export-csv")
def export_csv(
    session: Session = Depends(get_session),
    _: AppUser = Depends(get_current_user),
) -> Response:
    switches = session.exec(select(Switch)).all()
    rows = [
        {
            "site": switch.site.name if switch.site else "",
            "name": switch.name,
            "host": switch.host,
            "description": switch.description or "",
            "enabled": switch.enabled,
        }
        for switch in switches
    ]
    return Response(content=export_switches_csv(rows), media_type="text/csv")
