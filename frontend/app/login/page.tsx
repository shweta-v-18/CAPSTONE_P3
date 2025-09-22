// import Link from "next/link"
// import Image from "next/image"
// import { Button } from "@/components/ui/button"
// import { Input } from "@/components/ui/input"
// import { Card } from "@/components/ui/card"
// import { EyeIcon } from "lucide-react"

// export default function LoginPage() {
//   return (
//     <div className="min-h-screen bg-gradient-to-br from-sky-50 to-cyan-100 flex items-center justify-center p-4">
//       <Card className="w-full max-w-4xl overflow-hidden shadow-xl rounded-xl">
//         <div className="grid grid-cols-1 md:grid-cols-2">
//           {/* Left panel */}
//           <div className="bg-gradient-to-b from-cyan-500 to-blue-500 p-8 flex flex-col justify-center relative">
//             <Link href="/" className="absolute top-4 left-4 text-white hover:text-cyan-100">
//               ← Back
//             </Link>
//             <div className="space-y-6">
//               <h2 className="text-3xl font-bold text-white">Expert advice from top doctors</h2>
//               <div className="flex justify-center py-6">
//                 <Image src="/brain-icon.svg" alt="Brain Icon" width={200} height={200} className="object-contain" />
//               </div>
//             </div>
//             <div className="absolute bottom-0 left-0 right-0 h-24 bg-gradient-to-t from-cyan-500/50 to-transparent" />
//           </div>

//           {/* Right panel */}
//           <div className="p-8 flex flex-col justify-center">
//             <div className="space-y-6">
//               <div className="text-center mb-6">
//                 <h2 className="text-xl text-cyan-600 font-medium">Welcome back</h2>
//                 <p className="text-gray-500 text-sm">
//                   Log in to your account and we'll get you set up with our doctors
//                 </p>
//               </div>

//               <div className="space-y-4">
//                 <div className="space-y-2">
//                   <label htmlFor="email" className="text-sm font-medium text-gray-700">
//                     Email Address
//                   </label>
//                   <Input id="email" type="email" placeholder="Email Address" className="w-full" />
//                 </div>

//                 <div className="space-y-2">
//                   <label htmlFor="password" className="text-sm font-medium text-gray-700">
//                     Password
//                   </label>
//                   <div className="relative">
//                     <Input id="password" type="password" placeholder="Password" className="w-full pr-10" />
//                     <button className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500">
//                       <EyeIcon className="h-5 w-5" />
//                     </button>
//                   </div>
//                 </div>

//                 <Button className="w-full bg-teal-500 hover:bg-teal-600">Sign in</Button>

//                 <div className="text-center text-sm">
//                   <span className="text-gray-600">Don't have an account? </span>
//                   <Link href="/signup" className="text-teal-600 hover:text-teal-700 font-medium">
//                     Sign up
//                   </Link>
//                 </div>
//               </div>
//             </div>
//           </div>
//         </div>
//       </Card>
//     </div>
//   )
// }







// "use client";

// import Link from "next/link";
// import Image from "next/image";
// import { useRouter } from "next/navigation";
// import { Button } from "@/components/ui/button";
// import { Input } from "@/components/ui/input";
// import { Card } from "@/components/ui/card";
// import { EyeIcon } from "lucide-react";

// export default function LoginPage() {
//   const router = useRouter();

//   // const handleSignIn = () => {
//   //   // Simulating authentication (replace with actual logic if needed)
//   //   setTimeout(() => {
//   //     router.push("/upload");
//   //   }, 500);
//   // };
//   const handleSignIn = async () => {
//     try {
//       const response = await fetch("http://localhost:5000/api/login", {  // Replace with your backend URL
//         method: "POST",
//         headers: { "Content-Type": "application/json" },
//         body: JSON.stringify({ email, password }),
//       });
  
//       const data = await response.json();
  
//       if (response.ok) {
//         // Login successful
//         router.push("/upload");
//       } else {
//         // Login failed
//         setError(data.message || "Login failed. Please try again.");
//       }
//     } catch (err) {
//       console.error("Login error:", err);
//       setError("An error occurred. Please try again.");
//     }
//   };

//   return (
//     <div className="min-h-screen bg-gradient-to-br from-sky-50 to-cyan-100 flex items-center justify-center p-4">
//       <Card className="w-full max-w-4xl overflow-hidden shadow-xl rounded-xl">
//         <div className="grid grid-cols-1 md:grid-cols-2">
//           {/* Left panel */}
//           <div className="bg-gradient-to-b from-cyan-500 to-blue-500 p-8 flex flex-col justify-center relative">
//             <Link href="/" className="absolute top-4 left-4 text-white hover:text-cyan-100">
//               ← Back
//             </Link>
//             <div className="space-y-6">
//               <h2 className="text-3xl font-bold text-white">Expert advice from top doctors</h2>
//               <div className="flex justify-center py-6">
//                 <Image src="/brain-icon.svg" alt="Brain Icon" width={200} height={200} className="object-contain" />
//               </div>
//             </div>
//             <div className="absolute bottom-0 left-0 right-0 h-24 bg-gradient-to-t from-cyan-500/50 to-transparent" />
//           </div>

//           {/* Right panel */}
//           <div className="p-8 flex flex-col justify-center">
//             <div className="space-y-6">
//               <div className="text-center mb-6">
//                 <h2 className="text-xl text-cyan-600 font-medium">Welcome back</h2>
//                 <p className="text-gray-500 text-sm">
//                   Log in to your account and we'll get you set up with our doctors
//                 </p>
//               </div>

//               <div className="space-y-4">
//                 <div className="space-y-2">
//                   <label htmlFor="email" className="text-sm font-medium text-gray-700">
//                     Email Address
//                   </label>
//                   <Input id="email" type="email" placeholder="Email Address" className="w-full" />
//                 </div>

//                 <div className="space-y-2">
//                   <label htmlFor="password" className="text-sm font-medium text-gray-700">
//                     Password
//                   </label>
//                   <div className="relative">
//                     <Input id="password" type="password" placeholder="Password" className="w-full pr-10" />
//                     <button className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500">
//                       <EyeIcon className="h-5 w-5" />
//                     </button>
//                   </div>
//                 </div>

//                 <Button className="w-full bg-teal-500 hover:bg-teal-600" onClick={handleSignIn}>
//                   Sign in
//                 </Button>

//                 <div className="text-center text-sm">
//                   <span className="text-gray-600">Don't have an account? </span>
//                   <Link href="/signup" className="text-teal-600 hover:text-teal-700 font-medium">
//                     Sign up
//                   </Link>
//                 </div>
//               </div>
//             </div>
//           </div>
//         </div>
//       </Card>
//     </div>
//   );
// }
"use client"

import type React from "react"

import Link from "next/link"
import Image from "next/image"
import { useState } from "react"
import { useRouter } from "next/navigation"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Card } from "@/components/ui/card"
import { EyeIcon, EyeOffIcon } from 'lucide-react'
import { toast } from "@/hooks/use-toast"

export default function LoginPage() {
  const router = useRouter()
  const [formData, setFormData] = useState({
    email: "",
    password: "",
  })
  const [isLoading, setIsLoading] = useState(false)
  const [showPassword, setShowPassword] = useState(false)

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target
    setFormData({ ...formData, [name]: value })
  }

  const handleSignIn = async (e: React.FormEvent) => {
    e.preventDefault()

    const trimmedEmail = formData.email.trim()
    const trimmedPassword = formData.password.trim()

    if (!trimmedEmail || !trimmedPassword) {
      toast({
        title: "Error",
        description: "Please fill in all required fields",
        variant: "destructive",
      })
      return
    }

    setIsLoading(true)

    try {
      console.log("Making API call to /api/login")

      const response = await fetch("/api/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          email: trimmedEmail,
          password: trimmedPassword,
        }),
      })

      console.log("Response status:", response.status)

      const data = await response.json()
      console.log("Response data:", data)

      if (response.ok) {
        // Store token in localStorage
        localStorage.setItem("auth_token", data.token)
        localStorage.setItem("doctor_id", data.doctor.id)

        toast({
          title: "Success",
          description: "Login successful!",
        })

        // Redirect to upload page instead of dashboard
        router.push("/upload")
      } else {
        toast({
          title: "Error",
          description: data.message || "Login failed",
          variant: "destructive",
        })
      }
    } catch (error) {
      console.error("Login error:", error)
      toast({
        title: "Error",
        description: "Something went wrong. Please try again.",
        variant: "destructive",
      })
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-sky-50 to-cyan-100 flex items-center justify-center p-4">
      <Card className="w-full max-w-4xl overflow-hidden shadow-xl rounded-xl">
        <div className="grid grid-cols-1 md:grid-cols-2">
          {/* Left panel */}
          <div className="bg-gradient-to-b from-cyan-500 to-blue-500 p-8 flex flex-col justify-center relative">
            <Link href="/" className="absolute top-4 left-4 text-white hover:text-cyan-100">
              ← Back
            </Link>
            <div className="space-y-6">
              <h2 className="text-3xl font-bold text-white">Track Brain Health with AI Precision</h2>
              <p className="text-white/90">
                Log in to your account and we'll get you set up with our doctors
              </p>
              <div className="flex justify-center py-6">
                <Image
                  src="/placeholder.svg?height=200&width=200&text=Brain+AI"
                  alt="Brain AI Icon"
                  width={200}
                  height={200}
                  className="object-contain"
                />
              </div>
            </div>
            <div className="absolute bottom-0 left-0 right-0 h-24 bg-gradient-to-t from-cyan-500/50 to-transparent" />
          </div>

          {/* Right panel */}
          <div className="p-8 flex flex-col justify-center">
            <form onSubmit={handleSignIn} className="space-y-6">
              <div className="text-center mb-6">
                <h2 className="text-2xl font-bold text-gray-900 mb-2">Welcome back</h2>
                <p className="text-gray-600">
                  Log in to your account and we'll get you set up with our doctors
                </p>
              </div>

              <div className="space-y-4">
                <div className="space-y-2">
                  <label htmlFor="email" className="text-sm font-medium text-gray-700">
                    Email Address
                  </label>
                  <Input
                    id="email"
                    name="email"
                    type="email"
                    value={formData.email}
                    onChange={handleChange}
                    placeholder="Enter your email address"
                    className="w-full"
                    required
                  />
                </div>

                <div className="space-y-2">
                  <label htmlFor="password" className="text-sm font-medium text-gray-700">
                    Password
                  </label>
                  <div className="relative">
                    <Input
                      id="password"
                      name="password"
                      type={showPassword ? "text" : "password"}
                      value={formData.password}
                      onChange={handleChange}
                      placeholder="Enter your password"
                      className="w-full pr-10"
                      required
                    />
                    <button
                      type="button"
                      onClick={() => setShowPassword(!showPassword)}
                      className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 hover:text-gray-700"
                    >
                      {showPassword ? <EyeOffIcon className="h-5 w-5" /> : <EyeIcon className="h-5 w-5" />}
                    </button>
                  </div>
                </div>

                <Button type="submit" className="w-full bg-teal-500 hover:bg-teal-600" disabled={isLoading}>
                  {isLoading ? "Signing in..." : "Sign in"}
                </Button>

                <div className="text-center text-sm">
                  <span className="text-gray-600">Don't have an account? </span>
                  <Link href="/signup" className="text-teal-600 hover:text-teal-700 font-medium">
                    Sign up
                  </Link>
                </div>
              </div>
            </form>
          </div>
        </div>
      </Card>
    </div>
  )
}