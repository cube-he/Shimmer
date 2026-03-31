"""烹饪模式接口 - WebSocket 实时步骤计时器"""
import asyncio
import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.recipe import Recipe, CookingStep

router = APIRouter()


class CookingSession:
    """Single cooking session state"""
    def __init__(self, recipe_id: int, steps: list):
        self.recipe_id = recipe_id
        self.steps = steps  # List of {step_number, instruction, duration, tip}
        self.current_step = 0
        self.timer_running = False
        self.timer_remaining = 0  # seconds
        self.is_paused = False
        self.completed_steps: set = set()

    def get_state(self):
        step = self.steps[self.current_step] if self.current_step < len(self.steps) else None
        return {
            "type": "state",
            "recipe_id": self.recipe_id,
            "current_step": self.current_step,
            "total_steps": len(self.steps),
            "step": step,
            "timer_running": self.timer_running,
            "timer_remaining": self.timer_remaining,
            "is_paused": self.is_paused,
            "completed_steps": list(self.completed_steps),
            "progress": len(self.completed_steps) / len(self.steps) if self.steps else 0,
        }


@router.get("/{recipe_id}/steps", summary="获取烹饪步骤")
async def get_cooking_steps(recipe_id: int, db: AsyncSession = Depends(get_db)):
    """Get recipe cooking steps for cooking mode"""
    result = await db.execute(select(Recipe).where(Recipe.id == recipe_id))
    recipe = result.scalar_one_or_none()
    if not recipe:
        raise HTTPException(404, "食谱不存在")

    steps_result = await db.execute(
        select(CookingStep)
        .where(CookingStep.recipe_id == recipe_id)
        .order_by(CookingStep.step_number)
    )
    steps = steps_result.scalars().all()

    return {
        "recipe_id": recipe_id,
        "recipe_title": recipe.title,
        "total_time": recipe.total_time,
        "steps": [
            {
                "step_number": s.step_number,
                "instruction": s.instruction,
                "duration": s.duration,
                "tip": s.tip or "",
                "ai_tip": s.ai_tip or "",
                "image_url": s.image_url or "",
            }
            for s in steps
        ],
    }


@router.websocket("/{recipe_id}/ws")
async def cooking_websocket(websocket: WebSocket, recipe_id: int):
    """
    WebSocket endpoint for real-time cooking mode.

    Client sends:
    - {"action": "start"} - Start cooking session
    - {"action": "next_step"} - Move to next step
    - {"action": "prev_step"} - Move to previous step
    - {"action": "goto_step", "step": N} - Jump to step N
    - {"action": "start_timer"} - Start timer for current step
    - {"action": "pause_timer"} - Pause timer
    - {"action": "resume_timer"} - Resume timer
    - {"action": "reset_timer"} - Reset timer to step duration
    - {"action": "complete_step"} - Mark current step as completed
    - {"action": "finish"} - End cooking session

    Server sends:
    - {"type": "state", ...} - Full state update
    - {"type": "timer", "remaining": N} - Timer tick
    - {"type": "timer_done", "step": N} - Timer completed
    - {"type": "complete", "total_time": N} - Cooking finished
    - {"type": "error", "message": "..."} - Error
    """
    await websocket.accept()

    # Load recipe steps from DB
    from app.core.database import AsyncSessionLocal
    async with AsyncSessionLocal() as db:
        steps_result = await db.execute(
            select(CookingStep)
            .where(CookingStep.recipe_id == recipe_id)
            .order_by(CookingStep.step_number)
        )
        db_steps = steps_result.scalars().all()

    if not db_steps:
        await websocket.send_json({"type": "error", "message": "食谱步骤不存在"})
        await websocket.close()
        return

    steps = [
        {
            "step_number": s.step_number,
            "instruction": s.instruction,
            "duration": s.duration * 60,  # Convert to seconds
            "tip": s.tip or "",
        }
        for s in db_steps
    ]

    session = CookingSession(recipe_id, steps)
    timer_task = None

    async def run_timer():
        """Background timer that sends ticks"""
        nonlocal session
        while session.timer_remaining > 0 and session.timer_running:
            if not session.is_paused:
                await asyncio.sleep(1)
                if session.timer_remaining > 0 and session.timer_running and not session.is_paused:
                    session.timer_remaining -= 1
                    try:
                        await websocket.send_json({
                            "type": "timer",
                            "remaining": session.timer_remaining,
                            "step": session.current_step,
                        })
                    except Exception:
                        return
            else:
                await asyncio.sleep(0.1)

        if session.timer_remaining <= 0 and session.timer_running:
            session.timer_running = False
            try:
                await websocket.send_json({
                    "type": "timer_done",
                    "step": session.current_step,
                    "message": f"第 {session.current_step + 1} 步计时完成！",
                })
            except Exception:
                pass

    try:
        # Send initial state
        await websocket.send_json(session.get_state())

        while True:
            data = await websocket.receive_json()
            action = data.get("action", "")

            if action == "start":
                session.current_step = 0
                session.completed_steps.clear()
                await websocket.send_json(session.get_state())

            elif action == "next_step":
                if session.current_step < len(steps) - 1:
                    # Stop current timer
                    session.timer_running = False
                    session.current_step += 1
                    session.timer_remaining = 0
                    session.is_paused = False
                    await websocket.send_json(session.get_state())

            elif action == "prev_step":
                if session.current_step > 0:
                    session.timer_running = False
                    session.current_step -= 1
                    session.timer_remaining = 0
                    session.is_paused = False
                    await websocket.send_json(session.get_state())

            elif action == "goto_step":
                step_num = data.get("step", 0)
                if 0 <= step_num < len(steps):
                    session.timer_running = False
                    session.current_step = step_num
                    session.timer_remaining = 0
                    session.is_paused = False
                    await websocket.send_json(session.get_state())

            elif action == "start_timer":
                step = steps[session.current_step]
                duration = data.get("duration", step["duration"])
                if duration > 0:
                    session.timer_running = True
                    session.timer_remaining = duration
                    session.is_paused = False
                    if timer_task and not timer_task.done():
                        timer_task.cancel()
                    timer_task = asyncio.create_task(run_timer())
                    await websocket.send_json(session.get_state())

            elif action == "pause_timer":
                session.is_paused = True
                await websocket.send_json(session.get_state())

            elif action == "resume_timer":
                session.is_paused = False
                await websocket.send_json(session.get_state())

            elif action == "reset_timer":
                step = steps[session.current_step]
                session.timer_running = False
                session.timer_remaining = step["duration"]
                session.is_paused = False
                if timer_task and not timer_task.done():
                    timer_task.cancel()
                await websocket.send_json(session.get_state())

            elif action == "complete_step":
                session.completed_steps.add(session.current_step)
                session.timer_running = False
                # Auto-advance if not last step
                if session.current_step < len(steps) - 1:
                    session.current_step += 1
                    session.timer_remaining = 0
                    session.is_paused = False
                await websocket.send_json(session.get_state())

                # Check if all done
                if len(session.completed_steps) == len(steps):
                    await websocket.send_json({
                        "type": "complete",
                        "message": "恭喜！所有步骤已完成！",
                        "total_steps": len(steps),
                        "recipe_id": recipe_id,
                    })

            elif action == "finish":
                await websocket.send_json({
                    "type": "complete",
                    "message": "烹饪结束",
                    "completed_steps": len(session.completed_steps),
                    "total_steps": len(steps),
                })
                break

            else:
                await websocket.send_json({
                    "type": "error",
                    "message": f"未知操作: {action}",
                })

    except WebSocketDisconnect:
        pass
    except Exception as e:
        try:
            await websocket.send_json({"type": "error", "message": str(e)})
        except Exception:
            pass
    finally:
        if timer_task and not timer_task.done():
            timer_task.cancel()
