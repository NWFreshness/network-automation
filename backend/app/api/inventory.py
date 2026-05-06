from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.core.database import get_session
from app.core.security import get_current_user
from app.models.inventory import Site, Switch
from app.models.user import AppUser
from app.schemas.inventory import SiteCreate, SiteRead, SwitchCreate, SwitchRead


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
