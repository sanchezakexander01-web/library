from sqlalchemy.orm import Session
from datetime import datetime
from backend.models.user import Module, ModuleProgress, Reward


def get_modules(db: Session):
    """Retorna todos los módulos activos ordenados."""
    return db.query(Module).filter(
        Module.is_active == True
    ).order_by(Module.order_seq).all()


def get_or_create_progress(db: Session, child_id: int):
    """
    Obtiene o crea el progreso de todos los módulos para un niño.
    El primer módulo siempre está desbloqueado.
    """
    modules = get_modules(db)
    progress_list = []

    for i, module in enumerate(modules):
        progress = db.query(ModuleProgress).filter(
            ModuleProgress.child_id == child_id,
            ModuleProgress.module_id == module.module_id
        ).first()

        if not progress:
            # Primer módulo desbloqueado, resto bloqueados
            status = "unlocked" if i == 0 else "locked"
            progress = ModuleProgress(
                child_id=child_id,
                module_id=module.module_id,
                status=status
            )
            db.add(progress)

        progress_list.append((module, progress))

    db.commit()
    return progress_list


def get_progress_summary(db: Session, child_id: int):
    """Resumen del progreso total del niño."""
    progress_list = get_or_create_progress(db, child_id)
    total    = len(progress_list)
    completed = sum(
        1 for _, p in progress_list if p.status == "completed"
    )
    total_stars = sum(p.stars for _, p in progress_list)
    pct = int((completed / total) * 100) if total > 0 else 0

    return {
        "total_modules":     total,
        "completed_modules": completed,
        "total_stars":       total_stars,
        "progress_pct":      pct,
        "modules":           progress_list
    }


def unlock_next_module(db: Session, child_id: int, completed_module_id: int):
    """Desbloquea el siguiente módulo al completar uno."""
    modules = get_modules(db)
    for i, module in enumerate(modules):
        if module.module_id == completed_module_id:
            if i + 1 < len(modules):
                next_module = modules[i + 1]
                next_progress = db.query(ModuleProgress).filter(
                    ModuleProgress.child_id == child_id,
                    ModuleProgress.module_id == next_module.module_id
                ).first()
                if next_progress:
                    next_progress.status = "unlocked"
                    db.commit()
            break


def add_reward(db: Session, child_id: int, reward_type: str,
               name: str, trigger: str):
    """Agrega una recompensa al niño."""
    reward = Reward(
        child_id=child_id,
        type=reward_type,
        name=name,
        trigger_event=trigger
    )
    db.add(reward)
    db.commit()
    return reward


def get_rewards(db: Session, child_id: int):
    """Retorna todas las recompensas del niño."""
    return db.query(Reward).filter(
        Reward.child_id == child_id
    ).order_by(Reward.earned_at.desc()).all()