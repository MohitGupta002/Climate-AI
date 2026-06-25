# AI Climate Risk Assistant: In-Depth Project Roadmap

**Context & Problem:** Climate change is intensifying extreme events – heatwaves, floods and droughts – worldwide.  Recent science confirms that heatwaves and heavy rainfall are occurring more frequently and severely due to global warming.  However, students and citizens often lack clear, localized information about these risks and how to mitigate them. This project aims to build an **AI-powered chatbot** (“Climate Risk Assistant”) that explains local climate hazards (heat, flood, water scarcity, etc.), their causes, prevention strategies, and relevant government schemes or technologies.  It aligns with SDG 13 (“Climate Action: take urgent action to combat climate change”) and India’s climate missions (NAPCC 2008 and its eight National Missions). The assistant will retrieve facts from authoritative sources (IPCC reports, national guidelines) and combine them with real-time data to generate accurate, context-aware responses.

**Key Objectives:** 
- **User Guidance:** Answer queries about local climate risks (e.g. “Is my city under a heatwave alert?” “How can I prepare for floods?”). 
- **Educational Content:** Explain underlying causes (greenhouse effect, urban heat islands), health impacts (WHO notes heat stress causes fatalities), and prevention tips (e.g. hydration, early warning). 
- **Actionable Advice:** Recommend actions (seeking shade, evacuation plans, planting trees) and list relevant government schemes (e.g. NDMA disaster readiness, state heat action plans). 
- **Technology Stack:** Leverage IBM’s watsonx.ai/Granite LLMs (open-source, enterprise-friendly) and Google’s Gemini (free development tier) to power responses, with retrieval-augmented generation (RAG) to ground answers in factual data. 

## Data Sources & APIs

**Weather Data (Temperature, Rain, Flood):** Use free global weather APIs. *Open-Meteo* offers forecast and historical data without signup. For India-specific forecasts and warnings, India Meteorological Department (IMD) provides an API portal (authenticated) for real-time observations, city forecasts, and hazard bulletins. You can query Open-Meteo endpoints (latitude/longitude) for temperature, precipitation, etc., and parse JSON in Python or JS.

**Air Quality:** Leverage *OpenAQ*, a non-profit that aggregates air pollution measurements worldwide via an open API. It returns local PM₂.₅, PM₁₀, O₃, NO₂, etc. For India, the Central Pollution Control Board (CPCB) also publishes AQI data on data.gov.in or its portal (though no simple API). Using OpenAQ ensures we can show current air quality as part of climate risk (e.g. heat + pollution).

**Hydrological Data (Water Scarcity/Flood):** Use the *Open-Meteo Flood API*, which provides river discharge forecasts from the Global Flood Awareness System (GloFAS). Given coordinates, it returns future river flow rates (m³/s) that can flag flood risk. India’s Central Water Commission operates WRIS (Water Resources Information System) for reservoir levels – you could scrape or use the NWIC API if available. Global datasets (e.g. USGS streamflow) can supplement if needed.

**Knowledge Documents (RAG Sources):** Gather authoritative documents for the retrieval component: 
- **IPCC AR6 and climate reports:** IPCC summarizes climate risks (heat, floods, droughts). 
- **National Guidelines:** NDMA’s heatwave and disaster guidelines (e.g. threshold criteria for heat alert). 
- **Policy Documents:** India’s NAPCC 2008 (with 8 missions), national water mission, green India mission, etc. 
- **UN/SDG Reports:** UN SDG 13 targets (improving awareness and capacity). 
In practice, download PDFs or use web text, preprocess them (strip tables if needed), and index into a vector store for RAG.

**Example APIs & Data:** 
- *Open-Meteo Forecast API* (no key): `/v1/forecast?latitude=<lat>&longitude=<lon>&daily=temperature_2m_max`. 
- *Open-Meteo Flood API* (GloFAS): `/v1/flood?latitude=<lat>&longitude=<lon>`. 
- *OpenAQ API*: e.g. `GET https://api.openaq.org/v2/latest?city=Delhi`. 
- *IMD APIs*: register on IMD API portal to get city forecasts (e.g. heatwave advisories). 
- *NOAA CDO* (if global climate needed): requires token. 
- *NASA FIRMS* (fire data): for wildfire risk (not asked, but useful). 

Each data fetch will feed either directly into user answers (e.g. “today’s max temp is X°C”) or into the assistant’s analysis pipeline (e.g. LLM uses weather trends).

## System Architecture & Workflow

**High-Level Design:** The assistant follows a *retrieval-augmented generation* (RAG) architecture: at query time, it searches a knowledge base of climate docs and real-time data, then passes relevant context plus the user’s question to an LLM to generate the answer. IBM’s RAG pattern describes this flow: user query → vector DB search for top passages → LLM prompt with query+context → human-like response. We will implement this with IBM Granite models (for embeddings and generation) and/or Google Gemini. 

- **Embedding & Vector Store:** Preprocess collected documents (split into paragraphs), then use an embedding model (e.g. *Granite Embeddings* or any open embedding model) to convert text chunks into vectors. Store them in a vector database (FAISS, Pinecone, or watsonx Discovery) for semantic search. 

- **Retrieval:** When a user asks a question, retrieve the top-K most relevant chunks from the vector DB. For example, if asking about “flood prevention schemes”, the system finds relevant paragraphs from NDMA guidelines or policy docs. IBM’s pattern notes retrieving “top passages” that match the query.

- **LLM / Prompt:** Feed the retrieved context plus the user query into an LLM prompt. Options:
  - **IBM Granite Models:** Use Granite 4.1 (3B/8B) for inference; they are open-source and efficient. E.g. call via Hugging Face Transformers or IBM’s watsonx endpoint. Granite’s small model sizes suit fast inference. 
  - **Google Gemini (Interactions API):** For quick prototyping, call Gemini’s chat model via its API. There’s a free development tier (e.g. “gemini-2.5-flash” model) that allows testing without cost. 
  The prompt should instruct the model to answer as a climate expert, citing facts and giving actionable advice. Example prompt template: “Based on the following information, answer the question clearly: [context snippets]. Question: [user question].” The context can include bullet points from retrieved docs and recent weather data.

- **Agent Workflow (Multi-Agent):** Architecturally, one can use an orchestrator (LangChain agents or custom code) to manage tasks. For instance:
  - A **Data Agent** periodically fetches weather/AQI data from APIs and stores snapshots.
  - A **Query Agent** handles user input, calls the retriever and LLM.
  - **Specialist Agents:** could exist for specific tasks (WeatherAgent calls forecast API; RiskAgent computes risk scores; AnswerAgent composes the final answer).
  - You can implement this workflow using a library like LangChain (which has RAG agent templates) or an automation tool like n8n (as shown in Google’s Gemini tutorial).

**Architecture Diagram (conceptual):**

- **Frontend:** Simple chat UI (React or static HTML/JS) where users type questions and see answers.
- **Backend Server:** (Python/Node) handles requests. When user asks, backend:
  1. Optionally fetches any fresh API data (e.g. current temp from Open-Meteo).
  2. Queries the vector store with the user’s question to get context.
  3. Calls LLM (Granite/Gemini) with prompt = context + question.
  4. Returns the LLM’s answer to frontend.
- **Data Layer:** Vector DB (document embeddings), plus any relational DB for user logs if needed.
- **External APIs:** Open-Meteo, OpenAQ, IMD, etc., called as needed.

**Tools & Libraries:** Python packages like `requests` for HTTP APIs, `huggingface/transformers` or `ibm-watson` for models, `sentence-transformers` for embeddings, LangChain/LlamaIndex for RAG orchestration, and a vector store SDK (Pinecone/Chroma). For JavaScript, use `axios` for calls and any chat UI framework (plain JS or React). Deployment can use IBM Cloud (Watsonx.ai) or any cloud/VM. 

## Implementation Roadmap (1 Week)

1. **Day 1 – Setup & Data Gathering:** Define scope and gather resources. Register for API keys (OpenAQ, Gemini API in Google AI Studio). Clone IBM Granite models (via Hugging Face) and install required libraries (transformers, LangChain, etc.). Download reference documents: IPCC AR6 chapters on extremes, NDMA heatwave guidelines (PDF), NAPCC mission docs. Preprocess text (remove tables, split paragraphs).

2. **Day 2 – Data Ingestion & APIs:** Implement functions to fetch live data. Test Open-Meteo calls for weather and forecasts, verify JSON schema. Fetch OpenAQ data for key cities. If used, fetch reservoir data from India-WRIS. Store sample outputs. Begin building a small script to periodically update these (could just fetch on-demand for a few key locations).

3. **Day 3 – Knowledge Base Indexing:** Use a transformer (e.g. SentenceTransformer or Granite Embedding) to encode all document chunks into vectors. Set up a vector database (e.g. local FAISS or Pinecone). Index the embeddings. Test retrieval by querying known phrases from the docs (ensure relevant snippets return).

4. **Day 4 – LLM Integration & RAG:** Write the core QA function: given a user query, use the vector DB to retrieve top 3–5 contexts, then invoke the LLM. For example, in Python:
   ```python
   contexts = vector_db.search(query)  # retrieves text chunks
   prompt = f"Context: {contexts}\nQuestion: {user_question}\nAnswer:"
   answer = llm.generate(prompt)
   ```
   Test this with Granite: use `transformers.AutoModelForCausalLM` with a Granite checkpoint, or call Gemini API via `google-ai-generative` SDK. Ensure the LLM returns coherent text. Fine-tune the prompt format for best factuality.

5. **Day 5 – Chat Interface & Business Logic:** Develop a simple web interface (HTML/CSS/JS or React) for the chat. On submit, send the question to backend (FastAPI/Express), get response and display. Implement “ask and response” flow. Add any visualization (e.g. showing current AQI or a map image if desired). Integrate grammar/markup (links to sources optional).

6. **Day 6 – Testing & Refinement:** Run sample queries to evaluate. Check for errors: if LLM hallucinates, add guardrails (e.g. “If unsure, say ‘I do not have data’”). Expand the corpus if needed (add more reports). Compare LLM answers to expected facts. Iterate prompt to improve answer completeness (mention sources like IPCC facts or govt schemes explicitly).

7. **Day 7 – Evaluation & Documentation:** Finalize accuracy tests. Develop unit tests: e.g. known query -> expected data snippet. Evaluate metrics: response correctness (manually verify), retrieval precision (percentage of questions where top contexts contained the answer). Prepare a short user guide. Ensure code is clean and documented.

## Tech Stack & Tools (Examples)

- **Programming:** Python 3.9+ for backend and data processing; Node.js or simple HTML/JS for frontend chat. Use `FastAPI` or `Flask` (Python) and React or plain JS for UI. 
- **LLM/AI:** IBM Granite models for embedding and generation, or Gemini via Google AI SDK (free tier). LangChain or LlamaIndex for building the RAG pipeline. IBM’s watsonx Discovery service could optionally be used for vector store and enrichment. 
- **Data Storage:** Vector DB (FAISS, Chroma, or Pinecone) for embeddings. (Pinecone offers a free tier). A small SQL/NoSQL database (e.g. SQLite or Mongo) for caching API results or storing conversation logs.
- **APIs:** Use `requests` in Python. Example: 
  ```python
  res = requests.get(f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&hourly=temperature_2m")
  data = res.json()
  ```
  Similar calls for OpenAQ and Open-Meteo Flood.
- **Libraries:** `transformers` & `sentence-transformers`, `ibm-watsonx` SDK if using IBM APIs, `google-cloud-aiplatform` or `google-ai-generative` for Gemini. Frontend libs like Axios or Fetch API.
- **Hosting:** IBM Cloud or GCP for LLM inference (if needed), and a free hosting (Heroku, Render) for the web app.

## Example Datasets & Resources

- **IPCC AR6 (Working Group I, Chapter 11):** Contains global/regional data on heat/flood trends.
- **NDMA Guidelines:** PDF (Heat Wave Guidelines 2016/2024) – define local alert criteria.
- **IMD Local Forecasts:** City-wise bulletins (could scrape IMD or use their City Forecast portal).
- **Government Policy Docs:** NAPCC missions (esp. Water Mission), city/state climate action plans.
- **World Bank Climate Portal:** Country-level projections (Spatial data downloads) for scenarios.
- **Open Data Portals:** India’s data.gov.in for environment (AQI, rainfall), NASA’s open data for long-term climate variables.

Each of these can be downloaded and converted into text/JSON for the assistant to search. Free sources like Open-Meteo and OpenAQ are especially useful for real-time metrics.

## Evaluation Metrics and Testing

- **Answer Accuracy:** Create a small test set of sample questions (e.g. “What triggers a heatwave alert?”, “How to reduce flood risk?”) and verify the assistant’s responses against known answers. 
- **Retrieval Quality:** Measure if the RAG retriever returns relevant chunks. For a test query, check if the ground-truth answer exists in the retrieved passages.
- **User Satisfaction (qualitative):** If possible, get peer feedback on clarity/usefulness.
- **Latency:** Ensure response generation (including retrieval + LLM call) stays within acceptable time (ideally < 5 sec).
- **Robustness:** Test unexpected inputs (empty, off-topic) to ensure safe failure.

No formal ML training is needed; the main focus is on prompt engineering and data coverage.

## Design Considerations

- **Multi-Lingual:** For India, consider supporting Hindi (IPS suggests multi-language if needed). Granite supports English; Gemini has models in many languages.
- **Mobile-Friendly UI:** Ensure the chat interface works on mobile.
- **Ethical Use:** Provide disclaimers (“this is AI assistance, not an official warning”). Don’t claim guaranteed accuracy.
- **Updating Data:** Set a schedule to refresh embeddings when new reports come out (e.g. next IPCC AR7), and to cache API results to avoid rate limits.

## Conclusion

By combining real-time environmental data (APIs) with a grounded knowledge base (RAG on climate docs) and an AI language model (IBM Granite or Gemini), this project can deliver a functional climate risk chatbot. The step-by-step plan above covers the full pipeline: data acquisition, indexing, LLM integration, and UI deployment. With focused effort over a week, you can build a minimum viable assistant that answers questions like “Is it safe to travel to Mumbai next week during monsoon?” or “How can planting trees help reduce my carbon footprint?” 

**Sources:** Authoritative climate science (IPCC, WHO, NOAA) and tech documentation have guided this plan. Each data/API and architectural choice is grounded in these references to ensure factual and technical validity. 

