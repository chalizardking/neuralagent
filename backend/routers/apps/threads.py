from fastapi import APIRouter, Depends, status
from sqlmodel import Session, select, and_, update
from sqlalchemy.orm import selectinload
from dependencies.auth_dependencies import get_current_user_dependency
from db.database import get_session
from db.models import (User, Thread, ThreadStatus, ThreadTask, ThreadMessage, ThreadChatType, ThreadChatFromChoices,
                       ThreadTaskStatus, ThreadTaskPlan, ThreadTaskPlanStatus, PlanSubtask, SubtaskStatus)
from schemas.threads import ListThread, CreateThread, UpdateThread, ListThreadMessage, RetrieveThread, SendMessageObj
from typing import List
from utils.procedures import CustomError, extract_json
from utils import ai_helpers
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage
from utils import ai_prompts, llm_provider
import json


router = APIRouter(
    prefix='/apps/threads',
    tags=['apps', 'threads'],
    dependencies=[Depends(get_current_user_dependency)]
)


@router.get('', response_model=List[ListThread])
def list_threads(db: Session = Depends(get_session), user: User = Depends(get_current_user_dependency)):
    query = select(Thread).where(and_(
        Thread.user_id == user.id,
        Thread.status != ThreadStatus.DELETED
    )).order_by(Thread.created_at.desc())
    return db.exec(query)


@router.post('')
def create_thread(create_thread_obj: CreateThread, db: Session = Depends(get_session),
                  user: User = Depends(get_current_user_dependency)):

    # ⚡ Bolt Optimization: Use .limit(1).first() instead of .all() to prevent fetching all matching records
    # 💡 Why: len(query.all()) loads the entire result set into memory. .limit(1) guarantees O(1) fetch.
    # 📊 Impact: Avoids unbounded memory usage and slow DB scans, especially for users with many working threads
    has_working_thread = db.exec(select(Thread).where(and_(
        Thread.user_id == user.id,
        Thread.status == ThreadStatus.WORKING
    )).limit(1)).first() is not None
    if has_working_thread:
        raise CustomError(status.HTTP_400_BAD_REQUEST, 'Running_Thread')

    llm = llm_provider.get_llm(agent='classifier', temperature=0.1)

    # ⚡ Bolt Optimization: Use .join(Thread) instead of correlated .has() subqueries
    # 💡 What: Replaced Relationship.has() filters with an explicit SQL JOIN.
    # 🎯 Why: .has() generates a correlated EXISTS subquery for every row, which is inefficient. JOIN allows the DB to use foreign key indexes optimally.
    # 📊 Impact: Significantly faster execution plan for large tables with many users.
    previous_tasks = db.exec(select(ThreadTask).join(Thread).where(and_(
        Thread.user_id == user.id,
        Thread.status != ThreadStatus.DELETED,
    )).order_by(ThreadTask.created_at.desc()).limit(10)).all()
    previous_tasks_arr = []
    for previous_task in previous_tasks:
        previous_tasks_arr.append({
            'task': previous_task.task_text,
            'status': previous_task.status,
        })

    prompt = ChatPromptTemplate.from_messages([
        ('system', ai_prompts.CLASSIFIER_AGENT_PROMPT),
        HumanMessage(f'Previous Tasks (Limited to 10): \n {json.dumps(previous_tasks_arr)}'),
        ('user', create_thread_obj.task),
    ])

    chain = prompt | llm

    response = chain.invoke({})
    response_data = extract_json(response.content)

    if response_data.get('type') == 'desktop_task':
        if create_thread_obj.background_mode is True or response_data.get('is_background_mode_requested', False) is True:
            if response_data.get('is_browser_task') is False:
                raise CustomError(status.HTTP_400_BAD_REQUEST, 'Not_Browser_Task_BG_Mode')

    instance = Thread(
        title=ai_helpers.generate_thread_title(create_thread_obj.task),
        user_id=user.id,
        current_task=create_thread_obj.task,
    )
    db.add(instance)
    db.commit()
    db.refresh(instance)

    user_message = ThreadMessage(
        thread_id=instance.id,
        thread_chat_type=ThreadChatType.NORMAL_MESSAGE,
        thread_chat_from=ThreadChatFromChoices.FROM_USER,
        text=create_thread_obj.task,
    )
    db.add(user_message)
    db.commit()
    db.refresh(user_message)

    response_data['thread_id'] = instance.id

    if response_data.get('type') == 'desktop_task':
        thread_task = ThreadTask(
            thread_id=instance.id,
            task_text=create_thread_obj.task,
            needs_memory_from_previous_tasks=response_data.get('needs_memory_from_previous_tasks', False),
            background_mode=create_thread_obj.background_mode or response_data.get('is_background_mode_requested', False),
            extended_thinking_mode=create_thread_obj.extended_thinking_mode or response_data.get('is_extended_thinking_mode_requested', False),
        )
        db.add(thread_task)
        db.commit()
        db.refresh(thread_task)

        ai_message = ThreadMessage(
            thread_id=instance.id,
            thread_chat_type=ThreadChatType.CLASSIFICATION,
            thread_chat_from=ThreadChatFromChoices.FROM_AI,
            text=json.dumps(response_data),
        )
        db.add(ai_message)
        db.commit()
        db.refresh(ai_message)

        instance.status = ThreadStatus.WORKING
        db.add(instance)
        db.commit()
        db.refresh(instance)

        return response_data
    else:
        ai_message = ThreadMessage(
            thread_id=instance.id,
            thread_chat_type=ThreadChatType.CLASSIFICATION,
            thread_chat_from=ThreadChatFromChoices.FROM_AI,
            text=json.dumps(response_data),
        )
        db.add(ai_message)
        db.commit()
        db.refresh(ai_message)

        return response_data


@router.put('/{tid}')
def update_thread(tid: str, update_obj: UpdateThread, db: Session = Depends(get_session), user: User = Depends(get_current_user_dependency)):
    instance = db.exec(select(Thread).where(and_(
        Thread.id == tid,
        Thread.user_id == user.id,
        Thread.status != ThreadStatus.DELETED
    ))).first()

    if not instance:
        raise CustomError(status.HTTP_404_NOT_FOUND, 'Thread not found')

    instance.title = update_obj.title
    db.add(instance)
    db.commit()
    db.refresh(instance)

    return {'message': 'Success'}


@router.delete('/{tid}')
def delete_thread(tid: str, db: Session = Depends(get_session), user: User = Depends(get_current_user_dependency)):
    instance = db.exec(select(Thread).where(and_(
        Thread.id == tid,
        Thread.user_id == user.id,
        Thread.status != ThreadStatus.DELETED
    ))).first()

    if not instance:
        raise CustomError(status.HTTP_404_NOT_FOUND, 'Thread not found')

    if instance.status == ThreadStatus.WORKING:
        raise CustomError(status.HTTP_400_BAD_REQUEST, 'Cannot_Delete_Working_Thread')

    instance.status = ThreadStatus.DELETED
    db.add(instance)
    db.commit()
    db.refresh(instance)

    return {'message': 'Success'}


@router.get('/{tid}', response_model=RetrieveThread)
def retrieve_thread(tid: str, db: Session = Depends(get_session), user: User = Depends(get_current_user_dependency)):
    # ⚡ Bolt Optimization: Eager load `thread_tasks` to prevent N+1 queries during schema serialization
    # 💡 What: Added `.options(selectinload(Thread.thread_tasks))` to the query.
    # 🎯 Why: Without eager loading, returning `response_model=RetrieveThread` triggers a separate lazy-load DB query for the tasks of each thread.
    # 📊 Impact: Eliminates N+1 queries, significantly reducing database I/O and serialization latency.
    instance = db.exec(select(Thread).where(and_(
        Thread.id == tid,
        Thread.user_id == user.id,
        Thread.status != ThreadStatus.DELETED
    )).options(selectinload(Thread.thread_tasks))).first()

    if not instance:
        raise CustomError(status.HTTP_404_NOT_FOUND, 'Thread not found')

    return instance


@router.get('/{tid}/thread_messages', response_model=List[ListThreadMessage])
def thread_messages(tid: str, db: Session = Depends(get_session), user: User = Depends(get_current_user_dependency)):
    # ⚡ Bolt Optimization: Use .join(Thread) instead of .has() and eager load `thread_task`
    # 💡 What: Replaced correlated EXISTS subquery with JOIN, and added `selectinload` for the `thread_task` relationship.
    # 🎯 Why: .has() generates an inefficient correlated subquery. Additionally, Pydantic schema serialization lazily fetches `thread_task` for every message, causing an N+1 problem.
    # 📊 Impact: O(1) query complexity instead of O(N) database queries, dramatically speeding up chat history loading.
    query = select(ThreadMessage).join(Thread).where(and_(
        ThreadMessage.thread_id == tid,
        Thread.user_id == user.id,
    )).order_by(ThreadMessage.created_at.asc()).options(selectinload(ThreadMessage.thread_task))
    return db.exec(query)


@router.post('/cancel_all_running_tasks')
def cancel_all_running_tasks(db: Session = Depends(get_session), user: User = Depends(get_current_user_dependency)):
    db.exec(update(Thread).where(Thread.status == ThreadStatus.WORKING).values(
        status=ThreadStatus.STANDBY,
    ))

    db.exec(update(ThreadTask).where(ThreadTask.status == ThreadTaskStatus.WORKING).values(
        status=ThreadTaskStatus.CANCELED,
    ))

    db.exec(update(ThreadTaskPlan).where(ThreadTaskPlan.status == ThreadTaskPlanStatus.ACTIVE).values(
        status=ThreadTaskPlanStatus.CANCELED,
    ))

    db.exec(update(PlanSubtask).where(PlanSubtask.status == SubtaskStatus.ACTIVE).values(
        status=SubtaskStatus.CANCELED,
    ))

    db.commit()

    return {'message': 'Success'}


@router.post('/{tid}/cancel_task')
def cancel_running_task(tid: str, db: Session = Depends(get_session), user: User = Depends(get_current_user_dependency)):
    instance = db.exec(select(Thread).where(and_(
        Thread.id == tid,
        Thread.user_id == user.id,
        Thread.status != ThreadStatus.DELETED
    ))).first()

    if not instance:
        raise CustomError(status.HTTP_404_NOT_FOUND, 'Thread not found')

    if instance.status != ThreadStatus.WORKING:
        raise CustomError(status.HTTP_400_BAD_REQUEST, 'Not_Running')

    instance.status = ThreadStatus.STANDBY
    db.add(instance)
    db.commit()
    db.refresh(instance)

    running_task = db.exec(select(ThreadTask).where(and_(
        ThreadTask.thread_id == tid,
        ThreadTask.status == ThreadTaskStatus.WORKING
    ))).first()

    if running_task:
        running_task.status = ThreadTaskStatus.CANCELED
        db.add(running_task)
        db.commit()
        db.refresh(running_task)

        db.exec(update(ThreadTaskPlan).where(ThreadTaskPlan.thread_task_id == running_task.id).values(
            status=ThreadTaskPlanStatus.CANCELED,
        ))

        # ⚡ Bolt Optimization: Use .in_() with a subquery instead of .has() for UPDATE statements
        # 💡 What: Replaced `PlanSubtask.plan.has(...)` with `PlanSubtask.thread_task_plan_id.in_(...)`.
        # 🎯 Why: Correlated subqueries (`.has()`) inside UPDATE statements are poorly supported across SQL dialects and are inefficient. `.in_()` ensures standard SQL execution and better performance.
        # 📊 Impact: Prevents potential database lock-ups and ensures optimized batch updates for subtasks.
        plan_subquery = select(ThreadTaskPlan.id).where(ThreadTaskPlan.thread_task_id == running_task.id)
        db.exec(update(PlanSubtask).where(PlanSubtask.thread_task_plan_id.in_(plan_subquery)).values(
            status=SubtaskStatus.CANCELED,
        ))

    ai_message = ThreadMessage(
        thread_id=instance.id,
        thread_task_id=running_task.id,
        thread_chat_type=ThreadChatType.DESKTOP_USE,
        thread_chat_from=ThreadChatFromChoices.FROM_AI,
        text=json.dumps({'actions': [{'action': 'task_canceled'}]}),
    )
    db.add(ai_message)
    db.commit()
    db.refresh(ai_message)

    return {'message': 'Success'}


@router.post('/{tid}/send_message')
def send_message(tid: str, obj: SendMessageObj, db: Session = Depends(get_session),
                 user: User = Depends(get_current_user_dependency)):
    instance = db.exec(select(Thread).where(and_(
        Thread.id == tid,
        Thread.user_id == user.id,
        Thread.status != ThreadStatus.DELETED
    ))).first()

    if not instance:
        raise CustomError(status.HTTP_404_NOT_FOUND, 'Thread not found')

    # ⚡ Bolt Optimization: Use .limit(1).first() instead of .all() to prevent fetching all matching records
    # 💡 Why: len(query.all()) loads the entire result set into memory. .limit(1) guarantees O(1) fetch.
    # 📊 Impact: Avoids unbounded memory usage and slow DB scans, especially for users with many working threads
    has_working_thread = db.exec(select(Thread).where(and_(
        Thread.user_id == user.id,
        Thread.status == ThreadStatus.WORKING
    )).limit(1)).first() is not None
    if has_working_thread:
        raise CustomError(status.HTTP_400_BAD_REQUEST, 'Running_Thread')

    llm = llm_provider.get_llm(agent='classifier', temperature=0.1)

    # ⚡ Bolt Optimization: Use .join(Thread) instead of correlated .has() subqueries
    # 💡 What: Replaced Relationship.has() filters with an explicit SQL JOIN.
    # 🎯 Why: .has() generates a correlated EXISTS subquery for every row, which is inefficient. JOIN allows the DB to use foreign key indexes optimally.
    # 📊 Impact: Significantly faster execution plan for large tables with many users.
    previous_tasks = db.exec(select(ThreadTask).join(Thread).where(and_(
        Thread.user_id == user.id,
        Thread.status != ThreadStatus.DELETED,
    )).order_by(ThreadTask.created_at.desc()).limit(10)).all()
    previous_tasks_arr = []
    for previous_task in previous_tasks:
        previous_tasks_arr.append({
            'task': previous_task.task_text,
            'status': previous_task.status,
        })

    prompt = ChatPromptTemplate.from_messages([
        ('system', ai_prompts.CLASSIFIER_AGENT_PROMPT),
        HumanMessage(f'Previous Tasks (Limited to 10): \n {json.dumps(previous_tasks_arr)}'),
        ('user', obj.text),
    ])

    chain = prompt | llm

    response = chain.invoke({})
    response_data = extract_json(response.content)

    if response_data.get('type') == 'desktop_task':
        if obj.background_mode is True or response_data.get('is_background_mode_requested', False) is True:
            if response_data.get('is_browser_task') is False:
                raise CustomError(status.HTTP_400_BAD_REQUEST, 'Not_Browser_Task_BG_Mode')

    user_message = ThreadMessage(
        thread_id=instance.id,
        thread_chat_type=ThreadChatType.NORMAL_MESSAGE,
        thread_chat_from=ThreadChatFromChoices.FROM_USER,
        text=obj.text,
    )
    db.add(user_message)
    db.commit()
    db.refresh(user_message)

    if response_data.get('type') == 'desktop_task':
        thread_task = ThreadTask(
            thread_id=instance.id,
            task_text=obj.text,
            needs_memory_from_previous_tasks=response_data.get('needs_memory_from_previous_tasks', False),
            background_mode=obj.background_mode or response_data.get('is_background_mode_requested', False),
            extended_thinking_mode=obj.extended_thinking_mode or response_data.get('is_extended_thinking_mode_requested', False),
        )
        db.add(thread_task)
        db.commit()
        db.refresh(thread_task)

        ai_message = ThreadMessage(
            thread_id=instance.id,
            thread_chat_type=ThreadChatType.CLASSIFICATION,
            thread_chat_from=ThreadChatFromChoices.FROM_AI,
            text=json.dumps(response_data),
        )
        db.add(ai_message)
        db.commit()
        db.refresh(ai_message)

        instance.status = ThreadStatus.WORKING
        db.add(instance)
        db.commit()
        db.refresh(instance)

        return response_data
    else:
        ai_message = ThreadMessage(
            thread_id=instance.id,
            thread_chat_type=ThreadChatType.CLASSIFICATION,
            thread_chat_from=ThreadChatFromChoices.FROM_AI,
            text=json.dumps(response_data),
        )
        db.add(ai_message)
        db.commit()
        db.refresh(ai_message)

        return response_data
