from dataclasses import dataclass
from pathlib import Path
import sqlite3


@dataclass
class Memory:
    category: str
    content: str
    importance: int=5
    id: int|None = None
    created_at: str|None = None
    updated_at: str|None = None

    def to_context(self) -> str:
        return f"[{self.category}, {self.importance}/10] {self.content}"
    

class Hippocampus:
    def __init__(self, db_path="src/data/memory.db"):
        self.connection = sqlite3.connect(db_path)
        self.connection.row_factory = sqlite3.Row
        self.cursor = self.connection.cursor()
            
        self.create_table()


    def create_table(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS hippocampus (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                content TEXT NOT NULL,
                importance INTEGER DEFAULT 5
                    CHECK (importance BETWEEN 1 AND 10),
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        self.connection.commit()


    def add_memory(self, memory: Memory):
        self.cursor.execute("""
            INSERT INTO hippocampus (category, content, importance)
            VALUES (?, ?, ?)
            """, (
            memory.category,
            memory.content,
            memory.importance
        ))
        
        self.connection.commit()

        memory.id = self.cursor.lastrowid
        return memory.id

    def get_context(self) -> str:
        return "\n".join(
            memory.to_context()
            for memory in self.get_all_memories()
        )


    def get_memory(self, id: int):
        self.cursor.execute("SELECT * FROM hippocampus WHERE id = ?", (id,))

        row = self.cursor.fetchone()

        if row is None:
            return None

        return Memory(**dict(row))

    def get_all_memories(self):
        self.cursor.execute("""
            SELECT * FROM hippocampus
            ORDER BY importance DESC
        """)

        memories = self.cursor.fetchall()

        return [Memory(**dict(memory)) for memory in memories]



    def update_memory(self, memory: Memory):
        if memory.id is None:
            raise ValueError("Memory must have an ID")

        self.cursor.execute("""
            UPDATE hippocampus
            SET category = ?,
            content = ?,
            importance = ?,
            updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (
            memory.category,
            memory.content,
            memory.importance,
            memory.id
        ))

        self.connection.commit()

        return self.cursor.rowcount > 0


    def delete_memory(self, id: int):
        self.cursor.execute("""
            DELETE FROM hippocampus WHERE id = ?
        """, (id,))

        self.connection.commit()

        return self.cursor.rowcount > 0



    def search_memories(self, query: str) -> list[Memory]:
        self.cursor.execute("""
            SELECT * FROM hippocampus
            WHERE content LIKE ? OR category LIKE ?
            ORDER BY importance DESC
        """, (
            f"%{query}%",
            f"%{query}%"
        ))

        rows = self.cursor.fetchall()

        return [Memory(**dict(row)) for row in rows]



    def close(self):
        self.connection.close()   
    
    
if __name__ == "__main__":
    hippo = Hippocampus()
    
    user_name = Memory(
        category="relationships",
        content="Coleson has many cousins on his dads side; including Evan(16), Kaleb(21), Ayden(18), Emily(19), Grayson(11), Paxton(12) ",
        importance=5
    )

    print(hippo.get_memory(1))
    memories = hippo.get_all_memories()
    print(memories)

    # hippo.add_memory(user_name)
