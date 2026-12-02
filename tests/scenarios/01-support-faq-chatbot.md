# Scenario 01: Customer support FAQ chatbot

We are a regional e-commerce company (one product team of 4 engineers). We want an AI chatbot on our website that answers customer questions about shipping, returns, payment methods, and order changes. Our support team maintains about 150 FAQ entries (roughly 25,000 words total) that change a few times per month. Order-status questions should link the customer to the existing "track my order" page; the bot does not need to access order data. Traffic: about 2,000 conversations per day, peaking around 3 per second during sales. Answers should arrive within ~3 seconds. If the bot cannot answer, it should hand off to the existing live-chat queue. Our stack is a Python/Django monolith on a single cloud VM with Postgres.

Our CTO suggested building it as a multi-agent system (a triage agent, a returns agent, a shipping agent, and a payments agent) with a vector database. Design the architecture.
