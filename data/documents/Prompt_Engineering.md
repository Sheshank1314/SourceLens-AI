# Prompt Engineering Techniques

Prompt engineering is the practice of designing and refining inputs (prompts) to guide generative AI models toward producing desired outputs. 

## Zero-Shot and Few-Shot Prompting

**Zero-Shot Prompting**: Asking a model to perform a task without providing any examples. For instance, "Translate the following English sentence to French."

**Few-Shot Prompting**: Providing the model with a few examples of the desired input and output before asking it to complete the task. This significantly improves accuracy for complex formatting or reasoning tasks.

## Chain of Thought (CoT)

Chain of Thought prompting encourages the LLM to explain its reasoning step-by-step before arriving at a final answer. By explicitly adding "Let's think step by step" to a prompt, models are less likely to make logical errors in math or logic puzzles, as the intermediate steps provide a scaffold for the final conclusion.

## System Prompts and Guardrails

In enterprise applications, developers use "System Prompts" to define the persona, rules, and boundaries of the AI. For example, a strict RAG system prompt might include rules like "Never invent information" and "Always cite your sources based on the provided Context."
