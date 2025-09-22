"use client"

import { useEffect, useRef } from "react"

export default function AnimatedBrain() {
  const canvasRef = useRef<HTMLCanvasElement>(null)

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return

    const ctx = canvas.getContext("2d")
    if (!ctx) return

    // Set canvas dimensions
    const setCanvasDimensions = () => {
      canvas.width = canvas.clientWidth
      canvas.height = canvas.clientHeight
    }

    setCanvasDimensions()
    window.addEventListener("resize", setCanvasDimensions)

    // Brain network parameters
    const nodes: { x: number; y: number; vx: number; vy: number; radius: number }[] = []
    const connections: { from: number; to: number; strength: number }[] = []
    const nodeCount = 100
    const connectionDistance = 80

    // Create nodes
    for (let i = 0; i < nodeCount; i++) {
      nodes.push({
        x: Math.random() * canvas.width,
        y: Math.random() * canvas.height,
        vx: (Math.random() - 0.5) * 0.5,
        vy: (Math.random() - 0.5) * 0.5,
        radius: Math.random() * 1.5 + 0.5,
      })
    }

    // Create connections
    for (let i = 0; i < nodes.length; i++) {
      for (let j = i + 1; j < nodes.length; j++) {
        const dx = nodes[i].x - nodes[j].x
        const dy = nodes[i].y - nodes[j].y
        const distance = Math.sqrt(dx * dx + dy * dy)

        if (distance < connectionDistance) {
          connections.push({
            from: i,
            to: j,
            strength: 1 - distance / connectionDistance,
          })
        }
      }
    }

    // Animation
    let animationFrameId: number
    let pulseTime = 0

    const animate = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height)
      pulseTime += 0.01

      // Update nodes
      nodes.forEach((node) => {
        node.x += node.vx
        node.y += node.vy

        // Bounce off edges
        if (node.x < 0 || node.x > canvas.width) node.vx *= -1
        if (node.y < 0 || node.y > canvas.height) node.vy *= -1

        // Draw nodes
        ctx.beginPath()
        ctx.arc(node.x, node.y, node.radius, 0, Math.PI * 2)
        ctx.fillStyle = "rgba(79, 209, 197, 0.8)"
        ctx.fill()
      })

      // Draw connections
      connections.forEach((connection) => {
        const fromNode = nodes[connection.from]
        const toNode = nodes[connection.to]

        const dx = fromNode.x - toNode.x
        const dy = fromNode.y - toNode.y
        const distance = Math.sqrt(dx * dx + dy * dy)

        if (distance < connectionDistance) {
          ctx.beginPath()
          ctx.moveTo(fromNode.x, fromNode.y)
          ctx.lineTo(toNode.x, toNode.y)

          // Pulse effect
          const pulseStrength = (Math.sin(pulseTime + connection.from * 0.1) + 1) * 0.5
          const alpha = connection.strength * 0.5 * pulseStrength

          ctx.strokeStyle = `rgba(79, 209, 197, ${alpha})`
          ctx.lineWidth = connection.strength * 1.5
          ctx.stroke()
        }
      })

      animationFrameId = requestAnimationFrame(animate)
    }

    animate()

    return () => {
      window.removeEventListener("resize", setCanvasDimensions)
      cancelAnimationFrame(animationFrameId)
    }
  }, [])

  return (
    <canvas
      ref={canvasRef}
      className="w-full h-full"
      style={{ filter: "drop-shadow(0 0 10px rgba(79, 209, 197, 0.5))" }}
    />
  )
}

