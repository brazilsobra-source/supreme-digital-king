import { useMemo, useState } from 'react';

const Screen1 = () => {
    const [selected, setSelected] = useState<string>('uptime');
    const [echoText, setEchoText] = useState<string>('Supreme Digital King');
    // arg placeholder (removed to satisfy lint)
    // eslint-disable-next-line @typescript-eslint/no-unused-vars
    const [_, setArg] = useState<string>('');


    const [output, setOutput] = useState<string>('🟢 টুল রেডি। কমান্ড নির্বাচন করুন।');
    const [running, setRunning] = useState<boolean>(false);

    const wsUrl = 'ws://localhost:8765/ws';

    const safeCommands = useMemo(
        () => [
            { key: 'uptime', label: '⏱️ uptime' },
            { key: 'whoami', label: '👤 whoami' },
            { key: 'ls', label: '📁 ls -la' },
            { key: 'pwd', label: '📍 pwd' },
            { key: 'date', label: '📅 date' },
            { key: 'hostname', label: '🛰️ hostname' },
            { key: 'python_version', label: '🐍 python3 -V' },
            { key: 'disk_usage', label: '💾 df -h /home' },
            { key: 'echo', label: '🗣️ echo' },
        ],
        [],
    );

    const sendCommand = () => {
        if (running) return;

        const cmdKey = selected;
        const payload = cmdKey === 'echo' ? `CMD:echo|${echoText}` : `CMD:${cmdKey}`;

        setRunning(true);
        setOutput('⏳ কমান্ড চালানো হচ্ছে (Safe allowlist)...');

        const ws = new WebSocket(wsUrl);
        ws.onopen = () => {
            ws.send(payload);
        };

        ws.onmessage = (event) => {
            const msg = event.data;
            if (typeof msg === 'string' && msg.startsWith('RESULT:')) {
                setOutput(msg.substring('RESULT:'.length));
                setRunning(false);
                ws.close();
            } else {
                // ignore telemetry JSON frames
            }
        };

        ws.onerror = () => {
            setOutput('❌ WebSocket error');
            setRunning(false);
            try {
                ws.close();
            } catch {
                // ignore
            }
        };

        ws.onclose = () => {
            // If closed before RESULT arrives, keep last output.
        };
    };

    return (
        <div className="w-full h-full p-6 bg-gradient-to-br from-[#070A14] to-[#13061F] overflow-y-auto">
            <h2 className="text-3xl md:text-4xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-neon-violet to-infinity-cyan mb-4">
                👑 ডিজিটাল কিং ড্যাশবোর্ড
            </h2>

            <p className="text-white/60 mb-6">Screen 1: Safe Tool Launcher (allowlist-only) · UI → WebSocket → Subprocess → RESULT</p>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <div className="bg-white/5 backdrop-blur-lg border border-imperial-gold/30 rounded-2xl p-6 shadow-xl">
                    <h3 className="text-imperial-gold text-lg mb-3">🔒 Safe Command Console</h3>

                    <div className="space-y-3">
                        <label className="block">
                            <span className="text-sm text-white/70">কমান্ড নির্বাচন</span>
                            <select
                                value={selected}
                                onChange={(e) => {
                                    setSelected(e.target.value);
                                    setArg('');

                                }}
                                className="mt-2 w-full bg-black/40 border border-white/10 rounded-xl p-2 text-white"
                            >
                                {safeCommands.map((c) => (
                                    <option key={c.key} value={c.key}>
                                        {c.label}
                                    </option>
                                ))}
                            </select>
                        </label>

                        {selected === 'echo' && (
                            <label className="block">
                                <span className="text-sm text-white/70">Echo message</span>
                                <input
                                    value={echoText}
                                    onChange={(e) => setEchoText(e.target.value)}
                                    placeholder="Type message"
                                    className="mt-2 w-full bg-black/40 border border-white/10 rounded-xl p-2 text-white"
                                />
                            </label>
                        )}

                        <button
                            onClick={sendCommand}
                            className="w-full bg-imperial-gold text-black px-4 py-3 rounded-xl font-bold hover:scale-[1.02] transition disabled:opacity-60"
                            disabled={running}
                        >
                            {running ? '⏳ চালানো হচ্ছে...' : '🚀 চালান (Safe)'}
                        </button>

                        <div className="text-xs text-white/50 leading-relaxed">
                            অনুমোদিত কমান্ডসমূহ: uptime, whoami, ls, pwd, date, hostname, python3 -V, df -h /home, echo
                        </div>
                    </div>
                </div>

                <div className="bg-white/5 backdrop-blur-lg border border-neon-violet/20 rounded-2xl p-6 shadow-xl">
                    <h3 className="text-neon-violet text-lg mb-3">📟 Output</h3>
                    <pre className="bg-black/40 border border-white/10 rounded-xl p-3 font-mono text-xs text-green-400 min-h-[200px] overflow-y-auto">
                        {output}
                    </pre>
                </div>
            </div>
        </div>
    );
};

export default Screen1;


