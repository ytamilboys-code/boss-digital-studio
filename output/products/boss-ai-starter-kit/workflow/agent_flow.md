# Voice workflow blueprint

1. Obtain explicit recording consent and show a visible recording state.
2. Transcribe audio locally or through the provider chosen by the operator.
3. Parse into a validated intent object (`action`, `fields`, `confidence`).
4. Ask the user to confirm any booking, ledger, CRM, or financial write.
5. Call an authenticated backend webhook; return a trace ID and clear result.
6. Retain only necessary audit metadata and provide a deletion path.

No live agent endpoint is configured in this starter.
