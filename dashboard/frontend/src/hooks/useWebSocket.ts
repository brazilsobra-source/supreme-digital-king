import { useEffect, useRef } from 'react';
import { useAppStore } from '../store/appStore';

const DEFAULT_WS_URL = 'ws://127.0.0.1:8765/ws';

export const useWebSocket = (url: string = DEFAULT_WS_URL) => {
    const wsRef = useRef<WebSocket | null>(null);
    const {
        updateBio,
        updateSystem,
        updateForge,
        updateNova,
        updateTemporal,
        updateOmni,
    } = useAppStore();

    useEffect(() => {
        const ws = new WebSocket(url);
        wsRef.current = ws;

        ws.onopen = () => {
            console.log('✅ WebSocket connected:', url);
        };

        ws.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);

                // backend currently sends: bio + health
                if (data?.bio) {
                    updateBio({
                        heart: data.bio.heart_rate,
                        stress: data.bio.stress_index,
                        sync: data.bio.bio_sync,
                    });
                }

                if (data?.health) {
                    const vals = Object.values(data.health) as Array<unknown>;
                    const avg = vals.length
                        ? vals.reduce((a: number, b: unknown) => a + (Number(b) || 0), 0) / vals.length
                        : 99;
                    updateSystem({ integrity: Math.max(0, Math.min(100, Number(avg.toFixed(2)))) });
                }

                // Optional future fields (won't break with current backend)
                if (data?.forge) updateForge(data.forge);
                if (data?.nova) updateNova(data.nova);
                if (data?.temporal) updateTemporal(data.temporal);
                if (data?.omni) updateOmni(data.omni);
            } catch (err) {
                console.error('❌ WS parse error', err);
            }
        };

        ws.onerror = (err) => {
            console.warn('⚠️ WebSocket error', err);
        };

        ws.onclose = () => {
            console.warn('⚠️ WebSocket closed. Reconnecting in 5s...');
            setTimeout(() => {
                if (wsRef.current?.readyState !== WebSocket.OPEN) {
                    window.location.reload();
                }
            }, 5000);
        };

        return () => {
            if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
                wsRef.current.close();
            }
        };
    }, [
        url,
        updateBio,
        updateSystem,
        updateForge,
        updateNova,
        updateTemporal,
        updateOmni,
    ]);
};

