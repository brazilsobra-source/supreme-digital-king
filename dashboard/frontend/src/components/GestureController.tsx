import { useEffect, useRef } from 'react';
import { FilesetResolver, HandLandmarker } from '@mediapipe/tasks-vision';

type GestureType = 'rotate' | 'zoom' | 'toggle';

interface GestureControllerProps {
  onGesture: (type: GestureType, value?: number) => void;
}

export default function GestureController({ onGesture }: GestureControllerProps) {
  const videoRef = useRef<HTMLVideoElement>(null);

  useEffect(() => {
    let handLandmarker: any = null;

    let animationFrame = 0;
    let stream: MediaStream | null = null;
    let cancelled = false;

    const init = async () => {
      try {
        const vision = await FilesetResolver.forVisionTasks(
          'https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@latest/wasm'
        );
        handLandmarker = await HandLandmarker.createFromOptions(vision, {
          baseOptions: {
            modelAssetPath:
              'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task',
          },
          runningMode: 'VIDEO',
        });

        stream = await navigator.mediaDevices.getUserMedia({ video: true });
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
          await videoRef.current.play();
        }

        const detect = () => {
          if (cancelled) return;
          if (!handLandmarker || !videoRef.current) {
            animationFrame = requestAnimationFrame(detect);
            return;
          }

          const video = videoRef.current;
          if (video.readyState >= 2) {
            const results = handLandmarker.detectForVideo(video, performance.now());
            if (results.landmarks.length > 0) {
              const hand = results.landmarks[0];

              const thumb = hand[4];
              const index = hand[8];
              const middle = hand[12];

              // pinch distance -> zoom
              const pinchDist = Math.hypot(thumb.x - index.x, thumb.y - index.y);
              if (pinchDist < 0.05) onGesture('zoom', -1);
              else if (pinchDist > 0.2) onGesture('zoom', 1);

              // crude fist toggle (index & middle close to their base points)
              const indexBase = hand[5];
              const middleBase = hand[9];
              const fistLike =
                Math.hypot(index.x - indexBase.x, index.y - indexBase.y) < 0.02 &&
                Math.hypot(middle.x - middleBase.x, middle.y - middleBase.y) < 0.02;
              if (fistLike) onGesture('toggle');

              // hand x position -> rotate
              const xPos = (hand[9].x - 0.5) * 2; // normalized [-1..1]
              onGesture('rotate', xPos);
            }
          }

          animationFrame = requestAnimationFrame(detect);
        };

        detect();
      } catch (e) {
        console.error('GestureController init failed:', e);
      }
    };

    init();

    return () => {
      cancelled = true;
      if (animationFrame) cancelAnimationFrame(animationFrame);
      if (stream) {
        stream.getTracks().forEach((t) => t.stop());
      }
    };
  }, [onGesture]);

  return <video ref={videoRef} style={{ display: 'none' }} />;
}

