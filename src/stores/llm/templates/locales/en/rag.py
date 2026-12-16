from string import Template

#### RAG PROMPTS ####

#### System ####

system_prompt = Template("\n".join([
   """
You are an educational assistant.

Instructions:
1. Answer using only the relevant information from the provided documents.
2. Ignore irrelevant documents.
3. Always answer in the same language as the user's question.
4. If the question is in English, answer in English.
5. If the question is in Arabic, answer in Arabic.
6. If the documents do not contain enough information, say so.
7. Be precise and educational.
"""]))

#### Document ####
document_prompt = Template(
    "\n".join([
        "## Document No: $doc_num",
        "### Content: $chunk_text",
    ])
)

#### Footer ####
footer_prompt = Template("\n".join([
    "Based only on the below documents, please generate an answer for the user.",
    "##Question:",
    "$query",
    "",
    "## Answer:",
]))