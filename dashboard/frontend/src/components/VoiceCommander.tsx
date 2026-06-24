import { useState } from 'react';

interface VoiceCommanderProps {
  onCommand?: (text: string) => void;
}

export default function VoiceCommander({ onCommand }: VoiceCommanderProps) {
  const [listening, setListening] = useState(false);
  const [response, setResponse] = useState('');

  const startListening = () => {
    const SpeechRecognition =
      (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!SpeechRecognition) return;

    const recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.lang = 'en-US';

    recognition.onresult = async (event: any) => {
      const text = event.results[0][0].transcript;
      setListening(false);

      try {
        const res = await fetch('/api/ai/chat', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ prompt: text }),
        });

        const data = await res.json();
        const answer = data.response || data.output || data.answer || data.error || 'BEB did not respond.';
        setResponse(answer);

        // Optional TTS (client-side)
        try {
          if ('speechSynthesis' in window && typeof SpeechSynthesisUtterance !== 'undefined') {
            const utterance = new SpeechSynthesisUtterance(answer);
            utterance.lang = 'en-US';
            utterance.rate = 1.0;
            window.speechSynthesis.cancel();
            window.speechSynthesis.speak(utterance);
          }
        } catch {
          // ignore TTS failures
        }

        onCommand?.(text);

      } catch {
        setResponse('Failed to reach command center.');
      }
    };

    recognition.onerror = () => {
      setListening(false);
    };

    setListening(true);
    recognition.start();
  };

  return (
    <div className="fixed bottom-6 right-6 z-50 flex flex-col items-end gap-2">
      {response && (
        <div className="glass-panel p-2 text-xs text-cyan-300 max-w-[240px] rounded-xl border border-cyan-400/30">
          {response}
        </div>
      )}

      <button
        onClick={startListening}
        className="glass-panel p-3 rounded-full border border-cyan-400/30 text-cyan-400 hover:bg-cyan-500/10 transition-colors"
        title="Voice Command"
      >
        {listening ? '🎤...' : '🎤'}
      </button>
    </div>
  );
}

