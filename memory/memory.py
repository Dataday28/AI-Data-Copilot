class ConversationMemory:
    def __init__(self):
        self.history = []

    def add(self, question: str, sql: str):
        self.history.append({
            "question": question,
            "sql": sql
        })

    def get_context(self) -> str:
        context = ""

        for item in self.history[-3:]:
            context += f"""
                Previous question: {item['question']}
                Generated SQL: {item['sql']}
            """

        return context