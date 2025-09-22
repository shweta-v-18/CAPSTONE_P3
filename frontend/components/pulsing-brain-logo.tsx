"use client"

import { useEffect, useRef } from "react"
import Image from "next/image"

export default function PulsingBrainLogo() {
  const containerRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const container = containerRef.current
    if (!container) return

    // Add a subtle pulse animation
    const pulse = () => {
      container.animate(
        [
          { transform: "scale(1)", filter: "brightness(1)" },
          { transform: "scale(1.05)", filter: "brightness(1.2)" },
          { transform: "scale(1)", filter: "brightness(1)" },
        ],
        {
          duration: 2000,
          iterations: Number.POSITIVE_INFINITY,
        },
      )
    }

    pulse()

    return () => {
      container.getAnimations().forEach((animation) => animation.cancel())
    }
  }, [])

  return (
    <div ref={containerRef} className="relative w-20 h-20">
      <Image src="/brain-ai-logo.png" alt="XAI-MedTrack Logo" fill className="object-contain" priority />
    </div>
  )
}

