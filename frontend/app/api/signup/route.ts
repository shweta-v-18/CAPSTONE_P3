// import { NextResponse } from "next/server"

// export async function POST(req: Request) {
//   const body = await req.json()
//   const { username, password } = body

//   // TODO: Add validation and save to DB
//   console.log("Signup Data:", { username, password })

//   return NextResponse.json({ message: "Signup successful" }, { status: 200 })
// }
// frontend/app/api/signup/route.ts

import { NextResponse } from "next/server"

export async function POST(request: Request) {
  try {
    const body = await request.json()
    const { email, password } = body

    console.log("Frontend API: Attempting to call backend signup for email:", email)

    // Call your backend API
    const backendUrl = "http://localhost:5000/api/auth/signup"
    console.log("Calling backend URL:", backendUrl)

    const response = await fetch(backendUrl, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ email, password }),
    })

    console.log("Backend response status:", response.status)
    console.log("Backend response ok:", response.ok)

    // Get response text first to see what we're getting
    const responseText = await response.text()
    console.log("Backend response text:", responseText)

    // Try to parse as JSON
    let data
    try {
      data = JSON.parse(responseText)
    } catch (parseError) {
      console.error("Failed to parse backend response as JSON:", parseError)
      console.error("Response was:", responseText)
      return NextResponse.json(
        { message: "Backend returned invalid response", details: responseText.substring(0, 200) },
        { status: 500 },
      )
    }

    if (!response.ok) {
      return NextResponse.json({ message: data.message || "Signup failed" }, { status: response.status })
    }

    return NextResponse.json(data)
  } catch (error) {
    console.error("Signup error:", error)

    // Type guard to handle unknown error type
    const errorMessage = error instanceof Error ? error.message : "Unknown error occurred"

    if (error instanceof TypeError && errorMessage.includes("fetch")) {
      return NextResponse.json(
        { message: "Cannot connect to backend server. Make sure backend is running on port 5000." },
        { status: 500 },
      )
    }

    return NextResponse.json({ message: "Internal server error", details: errorMessage }, { status: 500 })
  }
}
