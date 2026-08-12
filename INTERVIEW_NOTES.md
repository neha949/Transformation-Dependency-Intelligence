# Interview Notes

## 30-second explanation

This application is a transformation portfolio intelligence tool. It maps initiatives and their dependencies, detects shared-resource pressure, recommends a delivery sequence, highlights risks and bottlenecks, and lets a user add a new initiative during the evaluation.

## What is the AI doing?

The optional OpenAI integration receives the structured initiative portfolio and produces a management-oriented interpretation of dependencies, conflicts, sequencing, risks, resource collisions, and bottlenecks.

## Why use a graph?

Dependencies are naturally represented as a directed graph. An edge from Initiative A to Initiative B means B depends on A. This makes downstream impact and bottleneck analysis easier.

## What happens when a new initiative is added?

The new initiative is added to the portfolio JSON, its selected dependencies are converted into graph edges, shared resources are recalculated, and the analysis is generated again.

## Why is there an offline mode?

It makes the application reliable for an interview demo even if an API key is unavailable or an API request fails. The evaluator can still test the core dependency intelligence.

## Example live test

Add `AI Fraud Detection`.

Expected talking points:
- It consumes data from the Customer Data Platform.
- It can compete for Data Scientists and Backend Engineers.
- It adds another downstream dependency to the data foundation.
- Its position in the sequence should follow the systems and data it needs.
- A delay in the Customer Data Platform can affect another initiative.
