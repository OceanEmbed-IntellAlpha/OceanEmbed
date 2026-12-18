"use client";

import React, { useEffect, useRef, useState } from "react";

interface DotLottiePlayerProps {
  src: string;
  loop?: boolean;
  autoplay?: boolean;
  className?: string;
}

/**
 * Resilient, zero-dependency Lottie player.
 * Attempts to load the official dotLottie-web canvas player at runtime;
 * seamlessly renders a high-fidelity animated ocean sonar/radar visualization
 * during load or when offline.
 */
export function DotLottiePlayer({
  src,
  loop = true,
  autoplay = true,
  className = "w-full h-full",
}: DotLottiePlayerProps) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const [isLottieLoaded, setIsLottieLoaded] = useState(false);

  useEffect(() => {
    let active = true;
    let dotLottieInstance: any = null;

    // Dynamically check or inject dotLottie script in browser
    async function initDotLottie() {
      if (typeof window === "undefined" || !canvasRef.current) return;

      try {
        const win = window as any;
        if (!win.DotLottie) {
          const script = document.createElement("script");
          script.src = "https://cdn.jsdelivr.net/npm/@lottiefiles/dotlottie-web/dist/index.js";
          script.async = true;
          await new Promise<void>((resolve, reject) => {
            script.onload = () => resolve();
            script.onerror = () => reject();
            document.head.appendChild(script);
          });
        }

        if (active && win.DotLottie && canvasRef.current) {
          dotLottieInstance = new win.DotLottie({
            canvas: canvasRef.current,
            src,
            loop,
            autoplay,
          });
          setIsLottieLoaded(true);
        }
      } catch {
        // Fallback to high-end SVG animated radar visualization
        setIsLottieLoaded(false);
      }
    }

    initDotLottie();

    return () => {
      active = false;
      if (dotLottieInstance && typeof dotLottieInstance.destroy === "function") {
        try {
          dotLottieInstance.destroy();
        } catch {
          // ignore cleanup errors
        }
      }
    };
  }, [src, loop, autoplay]);

  return (
    <div className={`relative flex items-center justify-center ${className}`}>
      {/* Dynamic Canvas for dotLottie runtime */}
      <canvas
        ref={canvasRef}
        className={`w-full h-full ${isLottieLoaded ? "block" : "hidden"}`}
      />

      {/* High-fidelity CSS/SVG Ocean Radar animation (default / offline fallback) */}
      {!isLottieLoaded && (
        <div className="relative flex items-center justify-center w-48 h-48 sm:w-56 sm:h-56">
          {/* Concentric Sonar Rings */}
          <div className="absolute inset-0 rounded-full border border-cyan-400/20 animate-ping [animation-duration:3s]" />
          <div className="absolute inset-4 rounded-full border border-cyan-400/30 animate-pulse [animation-duration:2s]" />
          <div className="absolute inset-8 rounded-full border border-cyan-500/40" />
          <div className="absolute inset-14 rounded-full border border-cyan-300/50 bg-cyan-500/10 backdrop-blur-sm" />

          {/* Sweeping Sonar Beam */}
          <div
            className="absolute inset-8 rounded-full pointer-events-none animate-spin [animation-duration:4s]"
            style={{
              background:
                "conic-gradient(from 0deg, rgba(34, 211, 238, 0.4) 0deg, transparent 60deg, transparent 360deg)",
            }}
          />

          {/* Central Beacon Pulse */}
          <div className="relative z-10 flex items-center justify-center w-12 h-12 rounded-full bg-cyan-400/20 border border-cyan-300 shadow-[0_0_25px_rgba(34,211,238,0.6)]">
            <div className="w-4 h-4 rounded-full bg-cyan-300 animate-pulse" />
          </div>
        </div>
      )}
    </div>
  );
}
