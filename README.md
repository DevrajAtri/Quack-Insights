Deep Data Analyst Agent (MVP)
This project is an experimental AI system designed to answer data questions accurately and safely. It is currently being built in public as a Minimum Viable Product (MVP) to demonstrate a reliable alternative to standard "Text-to-SQL" chatbots.

The system uses a multi-agent architecture where agents communicate exclusively through a virtual file system. The core innovation is that it does not write raw SQL; instead, it generates Malloy, a semantic data language that ensures safer and more correct queries.

The Problem
Most AI data assistants fail because they are fragile. A single Large Language Model (LLM) is often asked to understand business logic, schema relationships, and complex SQL syntax all at once. This cognitive overload leads to hallucinations—where the AI invents columns or joins that do not exist—and execution errors.

The Solution
This architecture solves fragility by following one critical rule: No agent is allowed to do more than one type of reasoning. 

Instead of one big brain, the system uses three specialized roles:

Manager: Handles planning and orchestration.

Analyst: Handles business logic and intent.

Engineer: Handles syntax and execution.

This separation ensures that the agent analyzing the "business meaning" of a question never touches the database code, and the agent writing the code never has to guess the business intent.

Key Highlight: Malloy over SQL
The most distinct feature of this agent is its use of Malloy as the query language.

Standard AI agents try to write raw SQL, which is error-prone and difficult to validate. This agent writes Malloy code, which serves as a semantic enforcement layer. 

Safety: Malloy understands the object model (joins and measures) beforehand, preventing common "fan-out" errors.


Validation: The agent validates the Malloy code before it ever attempts to compile it into SQL or run it against the database. 
+1

Consistency: Complex logic is defined once in the Malloy model, so the AI doesn't have to rewrite 20 lines of SQL every time it needs a basic metric.

The Architecture (MVP)
To keep the system efficient while maintaining robustness, the MVP condenses the workflow into three core agents:

1. The Manager (Orchestrator)
The "Boss." This agent acts as the process manager. It receives user input and creates a structured execution plan (a to-do list). It assigns tasks to the other agents and decides if the job is complete. It never generates queries or analyzes data itself. 
+1

2. The Analyst (Business Brain)
The "Product Manager." This agent translates vague human questions into precise business requirements. It produces a structured intent file (e.g., defining "revenue" and specific time ranges) without worrying about how to query it. It is also responsible for reading the final data and summarizing it for the user. 
+1

3. The Engineer (The Builder)
The "Developer." This agent is a Malloy expert. It takes the clean requirements from the Analyst and converts them into valid Malloy syntax. It handles the validation, compilation to SQL, and safe execution against the database. 
+2

How It Works
The agents operate on a "Stateful File System" principle. They do not pass invisible context strings to each other. Instead, they read and write files to a shared directory. 
+1

Plan: The Manager creates a plan file listing the steps needed to solve the request.

Intent: The Analyst reads the request and writes an intent file (e.g., intent.json) clarifying filters and metrics.

Code: The Engineer reads the intent, writes a Malloy query file, and executes it.

Result: The raw results are saved to a file, which the Analyst reads to generate the final answer.

This file-based approach creates a perfect audit trail. If a query fails, you can open the files to see exactly what the Analyst asked for and what the Engineer wrote, making debugging significantly easier than with standard chatbots.
