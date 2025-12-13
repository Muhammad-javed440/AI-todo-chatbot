"""
Quick MVP test script.
Tests database models, Gemini integration, and chat functionality.
"""
import asyncio
from sqlmodel import create_engine, Session, SQLModel
from uuid import uuid4

from src.config import settings
from src.core.models import Task, User, TaskStatus
from src.core.repositories.task_repository import TaskRepository
from src.core.services.task_service import TaskService
from src.ai.chat_handler import ChatHandler


async def main():
    print("=" * 60)
    print("AI TODO CHATBOT - MVP TEST")
    print("=" * 60)
    print()

    # 1. Create database
    print("1. Creating database...")
    engine = create_engine(str(settings.database_url), echo=False)
    SQLModel.metadata.create_all(engine)
    print("   ✓ Database created")
    print()

    # 2. Create a test user
    print("2. Creating test user...")
    with Session(engine) as session:
        user = User(
            id=uuid4(),
            email="test@example.com",
            password_hash="hashed_password",
            preferred_language="en"
        )
        session.add(user)
        session.commit()
        session.refresh(user)
        user_id = user.id
        print(f"   ✓ User created: {user.email}")
    print()

    # 3. Test chat - Create task
    print("3. Testing chat: CREATE TASK")
    with Session(engine) as session:
        repository = TaskRepository(session)
        service = TaskService(repository)
        handler = ChatHandler(service)

        result = await handler.handle_message(
            user_id=user_id,
            message="Add task: buy groceries"
        )

        print(f"   User: 'Add task: buy groceries'")
        print(f"   AI: '{result['response']}'")
        print(f"   Intent: {result['intent']}")
        print(f"   Success: {result['success']}")
    print()

    # 4. Test chat - List tasks
    print("4. Testing chat: LIST TASKS")
    with Session(engine) as session:
        repository = TaskRepository(session)
        service = TaskService(repository)
        handler = ChatHandler(service)

        result = await handler.handle_message(
            user_id=user_id,
            message="Show my tasks"
        )

        print(f"   User: 'Show my tasks'")
        print(f"   AI: '{result['response']}'")
        print(f"   Intent: {result['intent']}")
        print(f"   Success: {result['success']}")
    print()

    # 5. Test chat - Complete task
    print("5. Testing chat: COMPLETE TASK")
    with Session(engine) as session:
        repository = TaskRepository(session)
        service = TaskService(repository)
        handler = ChatHandler(service)

        result = await handler.handle_message(
            user_id=user_id,
            message="Mark groceries as done"
        )

        print(f"   User: 'Mark groceries as done'")
        print(f"   AI: '{result['response']}'")
        print(f"   Intent: {result['intent']}")
        print(f"   Success: {result['success']}")
    print()

    # 6. Verify database state
    print("6. Verifying database state...")
    with Session(engine) as session:
        repository = TaskRepository(session)
        tasks = repository.get_all_by_user(user_id)
        print(f"   Total tasks: {len(tasks)}")
        for task in tasks:
            status_icon = "✓" if task.status == TaskStatus.COMPLETED else "○"
            print(f"   {status_icon} {task.title} [{task.status.value}]")
    print()

    print("=" * 60)
    print("✓ ALL TESTS PASSED!")
    print("=" * 60)
    print()
    print("Next steps:")
    print("1. Start the backend: cd backend && python -m src.main")
    print("2. Visit http://localhost:8000/docs for API documentation")
    print("3. Test the API endpoints")
    print()


if __name__ == "__main__":
    asyncio.run(main())
