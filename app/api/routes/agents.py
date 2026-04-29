from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.models import AgentDB, AgentResponse
from app.core.database import get_db

router = APIRouter(prefix="/agents", tags=["Agents"])


@router.get("")
async def list_agents(db: Session = Depends(get_db)):
    """列出所有Agent"""
    agents_db = db.query(AgentDB).all()
    
    return {
        "agents": [
            {
                "agent_id": a.agent_id,
                "name": a.name,
                "type": a.type,
                "status": a.status,
                "capabilities": a.capabilities,
                "performance_score": a.performance_score,
                "last_heartbeat": a.last_heartbeat.isoformat() if a.last_heartbeat else None
            }
            for a in agents_db
        ],
        "total": len(agents_db)
    }


@router.get("/{agent_id}", response_model=AgentResponse)
async def get_agent(agent_id: str, db: Session = Depends(get_db)):
    """获取Agent详情"""
    agent_db = db.query(AgentDB).filter(AgentDB.agent_id == agent_id).first()
    if not agent_db:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    return AgentResponse(
        agent_id=agent_db.agent_id,
        name=agent_db.name,
        type=agent_db.type,
        status=agent_db.status,
        current_task=agent_db.current_task,
        capabilities=agent_db.capabilities,
        performance_score=agent_db.performance_score,
        last_heartbeat=agent_db.last_heartbeat.isoformat() if agent_db.last_heartbeat else None,
        metadata=agent_db.agent_metadata
    )
