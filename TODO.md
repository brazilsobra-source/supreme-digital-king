# TODO - voice_engine fixes

## Planned edits (voice_engine.py)
- [ ] Priority 1: Fix `_record_command()` exception return to `return "", "en"`.
- [ ] Priority 2: Improve `listen_loop()` outer exception handling: log exception + keep running.
- [ ] Priority 2: Add STT timing diagnostics to `_record_command()` (start/finish/failed).
- [ ] Priority 3: Add callback compatibility layer using `inspect.signature` so 2/3-arg callbacks both work (keep current 3-arg behavior for `beb_main.py`).
- [ ] Priority 4: Replace hardcoded `preferred_device_index = 2` with config-driven (e.g. `voice_input_device_index`) and probe all devices if missing.

## After edits
- [ ] Run: `PYTHONPATH=. python -m compileall core`
- [ ] Run in new terminal: `tail -f /tmp/beb_response.txt`
- [ ] Trigger wake word and check: `grep -i "Wake word\|STT error\|LISTEN LOOP ERROR\|callback error" /tmp/beb_response.txt`

