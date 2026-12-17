import textwrap
import httpx
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from ollama import ResponseError

from app.generator import LLMUnavailableError, LLM_MODEL, OLLAMA_HOST, OLLAMA_TIMEOUT

client_kwargs = {"timeout": OLLAMA_TIMEOUT}

# dedent() removes unnecessary common indentation.
SYSTEM_RULES = textwrap.dedent("""
    You are a helpful assistant.
    Rules:
    1. Answer using only the provided context.
    2. If the answer is unavailable in the context, reply exactly: I don't know.
    3. Do not make up information.
    4. Include citations using [n] for the supporting facts.
""").strip()

prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_RULES),
    ("human", "Context:\n{context}\n\nQuestion:\n{question}")
])

# Other chat model integrations - ChatOpenAI, ChatAnthropic, ChatGroq
# ChatOllama is a chat model, Its response is an AIMessage
llm = ChatOllama(
    model=LLM_MODEL,
    base_url=OLLAMA_HOST,
    temperature=0,
    client_kwargs=client_kwargs
)

chain = prompt | llm | StrOutputParser()

def ask(context: str, question: str) -> str:
    """Generate an answer using the retrieved context."""
    try:
        return chain.invoke({
            "context": context,
            "question": question
        })
    except (ConnectionError, httpx.HTTPError, ResponseError) as e:
        raise LLMUnavailableError(f"Ollama request failed at {OLLAMA_HOST}") from e

# For dev testing

if __name__ == "__main__":
    from langchain_core.globals import set_debug
    # set_debug(True)

    # result = llm.invoke("Say hi") # result is an AIMessage, not a normal Python string

    # inputs = {
    #     "context": "[1] Python is a programming language.",
    #     "question": "Where is paris?"
    # }
    
    # result = chain.invoke(inputs)
    # print(result)

    try:
        answer = ask(
            context="[1] Python is a programming language.\n\n[2] Python is widely used for web development.",
            question="What is Python?"
        )

        print(type(answer))
        print(answer)

    except LLMUnavailableError as e:
        print(f"LLM Error: {e}")
