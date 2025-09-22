import { NextResponse } from "next/server"

export async function POST(request: Request) {
  try {
    const body = await request.json()
    const { email, password } = body

    console.log("Frontend API: Attempting to call backend login for email:", email)

    // Call your backend API
    const backendUrl = "http://localhost:5000/api/auth/login"
    console.log("Calling backend URL:", backendUrl)

    const response = await fetch(backendUrl, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ email, password }),
    })

    console.log("Backend response status:", response.status)

    if (!response.ok) {
      const errorText = await response.text()
      console.error("Backend error response:", errorText)
      return NextResponse.json(
        { message: "Login failed. Please check your credentials." },
        { status: response.status }
      )
    }

    const data = await response.json()
    console.log("Login successful:", data)

    return NextResponse.json(data)
  } catch (error) {
    console.error("Login error:", error)
    
    const errorMessage = error instanceof Error ? error.message : "Unknown error occurred"
    
    if (errorMessage.includes("fetch")) {
      return NextResponse.json(
        { message: "Cannot connect to backend server. Please make sure backend is running." },
        { status: 500 }
      )
    }

    return NextResponse.json(
      { message: "Internal server error. Please try again." },
      { status: 500 }
    )
  }
}