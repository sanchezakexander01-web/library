from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.db.database import get_db
from backend.services import module_service

router = APIRouter(prefix="/modules", tags=["Modulos"])


@router.get("/progress/{child_id}")
def get_progress(child_id: int, db: Session = Depends(get_db)):
    try:
        summary = module_service.get_progress_summary(db, child_id)
        result = {
            "total_modules":     summary["total_modules"],
            "completed_modules": summary["completed_modules"],
            "total_stars":       summary["total_stars"],
            "progress_pct":      summary["progress_pct"],
            "modules": [
                {
                    "module_id":   m.module_id,
                    "name":        m.name,
                    "type":        m.type,
                    "order_seq":   m.order_seq,
                    "description": m.description,
                    "color_hex":   m.color_hex,
                    "emoji":       m.emoji,
                    "status":      p.status,
                    "stars":       p.stars,
                    "pretest_score":  p.pretest_score,
                    "posttest_score": p.posttest_score,
                    "started_at":    str(p.started_at) if p.started_at else None,
                    "completed_at":  str(p.completed_at) if p.completed_at else None,
                }
                for m, p in summary["modules"]
            ]
        }
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/start/{child_id}/{module_id}")
def start_module(child_id: int, module_id: int,
                 db: Session = Depends(get_db)):
    from backend.models.user import ModuleProgress
    from datetime import datetime
    progress = db.query(ModuleProgress).filter(
        ModuleProgress.child_id  == child_id,
        ModuleProgress.module_id == module_id
    ).first()
    if not progress:
        raise HTTPException(status_code=404, detail="Progreso no encontrado")
    if progress.status == "locked":
        raise HTTPException(status_code=403, detail="Modulo bloqueado")
    if progress.status == "unlocked":
        progress.status     = "in_progress"
        progress.started_at = datetime.utcnow()
        db.commit()
    return {"message": "Modulo iniciado", "status": progress.status}


@router.get("/rewards/{child_id}")
def get_rewards(child_id: int, db: Session = Depends(get_db)):
    rewards = module_service.get_rewards(db, child_id)
    return [
        {
            "reward_id":    r.reward_id,
            "type":         r.type,
            "name":         r.name,
            "earned_at":    str(r.earned_at),
            "trigger_event": r.trigger_event,
        }
        for r in rewards
    ]