# Data Model: AI Todo Chatbot

**Date**: 2026-02-11
**Phase**: 1 (Design & Contracts)
**Status**: Complete

---

## Overview

This document defines the database schema for conversation persistence in the AI Todo Chatbot feature. The design maintains strict user isolation, supports stateless architecture, and integrates seamlessly with existing task management tables.

---

## Entity Relationship Diagram

```
┌──────────────────┐
│     users        │  (Existing - managed by Better Auth)
│──────────────────│
│ id (UUID) PK     │
│ email            │
│ name             │
│ created_at       │
└────────┬─────────┘
         │
         │ 1:N
         │
┌────────▼─────────┐
│  conversations   │  (New)
│──────────────────│
│ id (UUID) PK     │
│ user_id (UUID) FK│◄─── Enforces user isolation
│ title (VARCHAR)  │      (conversation belongs to user)
│ created_at       │
│ updated_at       │
└────────┬─────────┘
         │
         │ 1:N
         │
┌────────▼─────────┐
│    messages      │  (New)
│──────────────────│
│ id (UUID) PK     │
│ conversation_id  │◄─── Each message belongs to a conversation
│   (UUID) FK      │
│ role (ENUM)      │      'user' or 'assistant'
│ content (TEXT)   │
│ created_at       │
└──────────────────┘

┌──────────────────┐
│      tasks       │  (Existing)
│──────────────────│
│ id (UUID) PK     │
│ user_id (UUID) FK│◄─── Manipulated by MCP tools via AI
│ title (VARCHAR)  │
│ description      │
│ completed (BOOL) │
│ created_at       │
│ updated_at       │
└──────────────────┘
```

---

## Table Definitions

### 1. Conversations Table (New)

**Purpose**: Store chat sessions between users and AI assistant

```sql
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(200) NULL,  -- Optional: Excerpt of first user message
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    -- Indexes for performance
    INDEX idx_conversations_user_id (user_id),
    INDEX idx_conversations_updated_at (updated_at DESC)
);

-- Update trigger to maintain updated_at
CREATE TRIGGER update_conversations_updated_at
BEFORE UPDATE ON conversations
FOR EACH ROW
EXECUTE FUNCTION update_updated_at_column();
```

**Fields**:
| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `id` | UUID | No | gen_random_uuid() | Primary key, unique conversation ID |
| `user_id` | UUID | No | - | Foreign key to users table, enforces ownership |
| `title` | VARCHAR(200) | Yes | NULL | Optional conversation title (for future UI) |
| `created_at` | TIMESTAMP | No | CURRENT_TIMESTAMP | When conversation started |
| `updated_at` | TIMESTAMP | No | CURRENT_TIMESTAMP | When last message was added |

**Constraints**:
- **Primary Key**: `id` (UUID)
- **Foreign Key**: `user_id` REFERENCES `users(id)` ON DELETE CASCADE
- **Index**: `idx_conversations_user_id` for fast user-scoped queries
- **Index**: `idx_conversations_updated_at` for sorting by recent activity

**Business Rules**:
1. User can have multiple conversations
2. Each conversation belongs to exactly one user
3. Deleting a user cascades to delete all their conversations
4. Title is optional (can be auto-generated from first message in future)

---

### 2. Messages Table (New)

**Purpose**: Store individual messages within conversations

```sql
CREATE TABLE messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL CHECK (length(content) > 0),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    -- Indexes for performance
    INDEX idx_messages_conversation_id (conversation_id),
    INDEX idx_messages_conversation_created (conversation_id, created_at)
);
```

**Fields**:
| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `id` | UUID | No | gen_random_uuid() | Primary key, unique message ID |
| `conversation_id` | UUID | No | - | Foreign key to conversations table |
| `role` | VARCHAR(20) | No | - | 'user' or 'assistant' (who sent the message) |
| `content` | TEXT | No | - | Message text content |
| `created_at` | TIMESTAMP | No | CURRENT_TIMESTAMP | When message was sent |

**Constraints**:
- **Primary Key**: `id` (UUID)
- **Foreign Key**: `conversation_id` REFERENCES `conversations(id)` ON DELETE CASCADE
- **Check Constraint**: `role IN ('user', 'assistant')` - only two valid roles
- **Check Constraint**: `length(content) > 0` - messages cannot be empty
- **Index**: `idx_messages_conversation_id` for loading all messages in a conversation
- **Index**: `idx_messages_conversation_created` for chronological ordering

**Business Rules**:
1. Each message belongs to exactly one conversation
2. Messages alternate between 'user' and 'assistant' roles (enforced in application logic)
3. Deleting a conversation cascades to delete all its messages
4. Messages are immutable once created (no updates, only inserts)
5. Content cannot be empty string

---

### 3. Tasks Table (Existing - Reference Only)

**Purpose**: Store user's todo tasks (manipulated by AI via MCP tools)

```sql
CREATE TABLE tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL CHECK (length(title) > 0),
    description TEXT NULL,
    completed BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    INDEX idx_tasks_user_id (user_id),
    INDEX idx_tasks_user_completed (user_id, completed)
);
```

**Note**: This table already exists. No schema changes required. AI chatbot interacts with this table exclusively through MCP tools (add_task, list_tasks, complete_task, delete_task, update_task).

---

## SQLModel Definitions (Python)

### Conversation Model

```python
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime
from typing import Optional, List
import uuid

class Conversation(SQLModel, table=True):
    __tablename__ = "conversations"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="users.id", index=True)
    title: Optional[str] = Field(default=None, max_length=200)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    messages: List["Message"] = Relationship(back_populates="conversation")

    class Config:
        arbitrary_types_allowed = True
```

### Message Model

```python
from enum import Enum

class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"

class Message(SQLModel, table=True):
    __tablename__ = "messages"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    conversation_id: uuid.UUID = Field(foreign_key="conversations.id", index=True)
    role: MessageRole = Field(sa_column_kwargs={"nullable": False})
    content: str = Field(min_length=1)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    conversation: Optional[Conversation] = Relationship(back_populates="messages")

    class Config:
        arbitrary_types_allowed = True
```

---

## Database Migration

### Alembic Migration File

**Filename**: `backend/migrations/versions/002_add_conversations_messages.py`

```python
"""Add conversations and messages tables for AI chatbot

Revision ID: 002_add_conversations
Revises: 001_initial
Create Date: 2026-02-11 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
import uuid

# revision identifiers
revision = '002_add_conversations'
down_revision = '001_initial'
branch_labels = None
depends_on = None

def upgrade():
    # Create conversations table
    op.create_table(
        'conversations',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('title', sa.String(200), nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.TIMESTAMP(), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    )

    # Create indexes for conversations
    op.create_index('idx_conversations_user_id', 'conversations', ['user_id'])
    op.create_index('idx_conversations_updated_at', 'conversations', ['updated_at'], postgresql_using='btree', postgresql_ops={'updated_at': 'DESC'})

    # Create messages table
    op.create_table(
        'messages',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column('conversation_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('role', sa.String(20), nullable=False),
        sa.Column('content', sa.TEXT(), nullable=False),
        sa.Column('created_at', sa.TIMESTAMP(), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['conversation_id'], ['conversations.id'], ondelete='CASCADE'),
        sa.CheckConstraint("role IN ('user', 'assistant')", name='check_message_role'),
        sa.CheckConstraint("length(content) > 0", name='check_message_content_not_empty'),
    )

    # Create indexes for messages
    op.create_index('idx_messages_conversation_id', 'messages', ['conversation_id'])
    op.create_index('idx_messages_conversation_created', 'messages', ['conversation_id', 'created_at'])

def downgrade():
    # Drop indexes first
    op.drop_index('idx_messages_conversation_created')
    op.drop_index('idx_messages_conversation_id')
    op.drop_table('messages')

    op.drop_index('idx_conversations_updated_at')
    op.drop_index('idx_conversations_user_id')
    op.drop_table('conversations')
```

**Migration Commands**:
```bash
# Generate migration (if using auto-generate)
alembic revision --autogenerate -m "Add conversations and messages tables"

# Apply migration
alembic upgrade head

# Rollback migration (if needed)
alembic downgrade -1
```

---

## Query Patterns

### Create Conversation
```python
async def create_conversation(user_id: uuid.UUID, session: AsyncSession) -> Conversation:
    conversation = Conversation(user_id=user_id)
    session.add(conversation)
    await session.commit()
    await session.refresh(conversation)
    return conversation
```

### Add Message to Conversation
```python
async def add_message(
    conversation_id: uuid.UUID,
    role: MessageRole,
    content: str,
    session: AsyncSession
) -> Message:
    message = Message(
        conversation_id=conversation_id,
        role=role,
        content=content
    )
    session.add(message)

    # Update conversation's updated_at timestamp
    conversation = await session.get(Conversation, conversation_id)
    conversation.updated_at = datetime.utcnow()

    await session.commit()
    await session.refresh(message)
    return message
```

### Load Conversation History
```python
async def get_conversation_messages(
    conversation_id: uuid.UUID,
    user_id: uuid.UUID,
    limit: int = 100,
    session: AsyncSession
) -> List[Message]:
    # Verify user owns conversation
    conversation = await session.get(Conversation, conversation_id)
    if not conversation or conversation.user_id != user_id:
        raise NotFoundError("Conversation not found")

    # Load last N messages
    result = await session.execute(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.desc())
        .limit(limit)
    )
    messages = result.scalars().all()

    # Return in chronological order
    return list(reversed(messages))
```

### Get User's Recent Conversations
```python
async def get_user_conversations(
    user_id: uuid.UUID,
    limit: int = 10,
    session: AsyncSession
) -> List[Conversation]:
    result = await session.execute(
        select(Conversation)
        .where(Conversation.user_id == user_id)
        .order_by(Conversation.updated_at.desc())
        .limit(limit)
    )
    return result.scalars().all()
```

---

## Data Retention & Privacy

### Retention Policy
- **Conversations**: Retained indefinitely (until user deletes)
- **Messages**: Retained indefinitely (cascades with conversation deletion)
- **User Deletion**: CASCADE deletes all conversations and messages

### Privacy Considerations
1. **Logging**: Message content NOT logged (only message IDs and metadata)
2. **Encryption**: All communication over HTTPS
3. **Access Control**: Users can only access their own conversations
4. **Deletion**: Users can delete conversations (future feature)

### Future Enhancements
- Add `deleted_at` column for soft deletes
- Add `message_type` column for system messages, tool results, etc.
- Add `metadata` JSONB column for extensibility
- Add conversation search/filtering

---

## Performance Considerations

### Expected Load
- **Conversations**: ~1000 active conversations at peak
- **Messages**: ~10-20 messages per conversation average
- **Query Frequency**: ~100 queries/second at peak

### Optimization Strategies
1. **Indexes**: Composite index on (conversation_id, created_at) for chronological loading
2. **Pagination**: Limit to 100 messages per query to prevent memory issues
3. **Connection Pooling**: Reuse PostgreSQL connections (Neon Serverless handles this)
4. **Caching**: Optional Redis cache for active conversations (future)

### Estimated Storage
- **Message Size**: Average 100 bytes per message
- **Daily Messages**: 10,000 messages/day
- **Monthly Growth**: ~30MB/month (very manageable)

---

## Testing Strategy

### Unit Tests
- Model validation (role enum, content non-empty)
- Relationship integrity (conversation → messages)
- Constraint enforcement (foreign keys, check constraints)

### Integration Tests
- Create conversation → Add messages → Load history
- User isolation (User A cannot access User B's conversations)
- Cascade delete (delete conversation → messages deleted)
- Migration up/down (schema changes reversible)

### Performance Tests
- Load 100 messages: <50ms
- Create conversation + message: <100ms
- Query user's conversations: <50ms

---

## Schema Validation Checklist

- [x] All tables have primary keys (UUID)
- [x] Foreign keys properly defined with ON DELETE CASCADE
- [x] Indexes on frequently queried columns (user_id, conversation_id)
- [x] Check constraints for data integrity (role enum, content not empty)
- [x] Timestamps for audit trail (created_at, updated_at)
- [x] SQLModel classes match SQL schema
- [x] Migration file ready for deployment
- [x] Query patterns documented with examples

**Data Model Status**: ✅ COMPLETE
