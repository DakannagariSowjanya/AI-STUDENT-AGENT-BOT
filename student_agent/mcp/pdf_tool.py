from student_agent.rag_manager import rag_engine


def pdf_search_tool(question):

    try:

        context = rag_engine.retrieve(question)

        if context.strip() == "":
            return {
                "status": "error",
                "message": "No relevant information found."
            }

        return {
            "status": "success",
            "context": context
        }

    except Exception as e:

        return {
            "status": "error",
            "message": str(e)
        }