const jwt = require("jsonwebtoken")

module.exports = (req, res, next) => {
  try {
    // Get token from Authorization header
    const authHeader = req.headers.authorization

    if (!authHeader || !authHeader.startsWith("Bearer ")) {
      return res.status(401).json({ message: "Authentication required" })
    }

    const token = authHeader.split(" ")[1]

    // Verify token
    const decoded = jwt.verify(token, process.env.JWT_SECRET || "your-secret-key")

    // Add user data to request
    req.userData = decoded

    next()
  } catch (error) {
    return res.status(401).json({ message: "Authentication failed" })
  }
}
