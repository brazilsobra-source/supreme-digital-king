# TODO: Brain+Voice Integration (VoiceCommander → AI Brain)

- [x] Inspect existing `VoiceCommander.tsx` (found it already posts to `/api/ai/chat` and does client-side TTS)
- [x] Inspect `dashboard/server.py` for `/api/ai/chat` endpoint (found it returns simulated response)
- [ ] Confirm requirement: integrate real `HybridBrain` response (replace simulated stub)
- [x] Update `/api/ai/chat` to call `core.hybrid_brain.HybridBrain().think(prompt)` with safe import/fallback

- [ ] Verify UI displays AI answer (already done in `VoiceCommander.tsx`; keep consistent with response schema)
- [ ] Build & run dashboard; test voice flow + endpoint response

