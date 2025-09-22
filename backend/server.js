// // // server.js
// // const express = require('express');
// // const bodyParser = require('body-parser');
// // const cors = require('cors'); // ✅ ADD THIS
// // require('dotenv').config();

// // const app = express();
// // const PORT = process.env.PORT || 5000;

// // app.use(cors()); // ✅ ADD THIS LINE TO ENABLE CORS
// // app.use(bodyParser.json());

// // // Import routes
// // const patientRoutes = require('./routes/patients');
// // app.use('/api/patients', patientRoutes);

// // app.get('/', (req, res) => {
// //   res.send('XAI-MedTrack Backend Running');
// // });

// // app.listen(PORT, () => {
// //   console.log(`Server running on port ${PORT}`);
// // });

// //chnaged part coorrect one
// // // server.js
// // const express = require('express');
// // const bodyParser = require('body-parser');
// // const cors = require('cors');
// // require('dotenv').config();

// // const app = express();
// // const PORT = process.env.PORT || 5000;

// // app.use(cors());
// // app.use(bodyParser.json());

// // // ✅ Import routes
// // const patientRoutes = require('./routes/patients');
// // const authRoutes = require('./routes/auth');  // ✅ New auth routes for login/signup

// // // ✅ Use routes
// // app.use('/api/patients', patientRoutes);
// // app.use('/api', authRoutes);  // ✅ Mount at /api/signup and /api/login

// // //loginpart
// // const loginRoute = require('./routes/login');
// // app.use('/api/login', loginRoute);


// // // Default route
// // app.get('/', (req, res) => {
// //   res.send('XAI-MedTrack Backend Running');
// // });

// // app.listen(PORT, () => {
// //   console.log(`Server running on port ${PORT}`);
// // });

// // server.js
// const express = require('express');
// const bodyParser = require('body-parser');
// const cors = require('cors');
// require('dotenv').config();

// const app = express();
// const PORT = process.env.PORT || 5000;

// app.use(cors({
//   origin: 'http://localhost:3000', // ✅ Frontend URL
//   credentials: true
// }));
// app.use(bodyParser.json());

// // ✅ Import routes
// const patientRoutes = require('./routes/patients');
// const authRoutes = require('./routes/auth');  // ✅ Contains /login and /signup

// // ✅ Use routes
// app.use('/api/patients', patientRoutes);
// app.use('/api', authRoutes);  // ✅ Now handles /api/signup and /api/login

// // ✅ Test route
// app.get('/', (req, res) => {
//   res.send('XAI-MedTrack Backend Running');
// });

// app.listen(PORT, () => {
//   console.log(`Server running on port ${PORT}`);
// });
// server.js
// const express = require('express');
// const bodyParser = require('body-parser');
// const cors = require('cors');
// require('dotenv').config();

// // ✅ MySQL connection setup
// const mysql = require('mysql2');

// const connection = mysql.createConnection({
//   host: process.env.DB_HOST || 'localhost',  // Use .env file or default to localhost
//   user: process.env.DB_USER || 'root',  // Use .env file or default to root
//   password: process.env.DB_PASSWORD || 'mysql',  // Use .env file or hardcode for testing
//   database: process.env.DB_NAME || 'xai_medtrack_db'  // Use .env file or your database name
// });

// connection.connect((err) => {
//   if (err) {
//     console.error('MySQL connection error: ', err);
//     return;
//   }
//   console.log('MySQL connected successfully');
// });

// // Create the Express app
// const app = express();
// const PORT = process.env.PORT || 5000;

// // ✅ Enable CORS for frontend access
// app.use(cors({
//   origin: 'http://localhost:3000', // Replace with your frontend URL if deployed
//   credentials: true
// }));
// app.use(bodyParser.json());

// // ✅ Import routes
// const patientRoutes = require('./routes/patients');
// const authRoutes = require('./routes/auth');  // Handles /signup and /login

// // ✅ Use routes
// app.use('/api/patients', patientRoutes);
// app.use('/api', authRoutes);  // This handles /api/signup and /api/login

// // ✅ Default route for health check
// app.get('/', (req, res) => {
//   res.send('XAI-MedTrack Backend Running');
// });

// // ✅ Start the server
// app.listen(PORT, () => {
//   console.log(`Server running on port ${PORT}`);
// });



// server.js - Make sure this is the first line
require("dotenv").config()

const express = require("express")
const bodyParser = require("body-parser")
const cors = require("cors")
const path = require("path")

const app = express()
const PORT = process.env.PORT || 5000

console.log("Environment variables loaded:")
console.log("DB_HOST:", process.env.DB_HOST)
console.log("DB_USER:", process.env.DB_USER)
console.log("DB_NAME:", process.env.DB_NAME)
console.log("PORT:", process.env.PORT)
console.log("INFERENCE_SERVICE_URL:", process.env.INFERENCE_SERVICE_URL)

// CORS configuration
const corsOptions = {
  origin: process.env.ALLOWED_ORIGINS ? process.env.ALLOWED_ORIGINS.split(",") : ["http://localhost:3000"],
  credentials: true,
}

app.use(cors(corsOptions))
app.use(bodyParser.json())

// Serve uploaded files
app.use("/uploads", express.static(path.join(__dirname, "uploads")))

// Import routes with error handling
console.log("Loading routes...")
try {
  const authRoutes = require("./routes/auth")
  const patientRoutes = require("./routes/patients")
  const authMiddleware = require("./middleware/auth")

  // Use routes
  app.use("/api/auth", authRoutes)
  app.use("/api/patients", authMiddleware, patientRoutes)

  console.log("✅ Routes loaded successfully")
  console.log("✅ Auth routes mounted at /api/auth")
  console.log("✅ Patient routes mounted at /api/patients")
} catch (error) {
  console.error("❌ Error loading routes:", error.message)
  process.exit(1)
}

app.get("/", (req, res) => {
  res.json({ message: "XAI-MedTrack Backend Running", status: "OK" })
})

// Add a test route to verify routing works
app.get("/test", (req, res) => {
  res.json({ message: "Test route working" })
})

// List all routes for debugging
app.get("/routes", (req, res) => {
  const routes = []
  app._router.stack.forEach((middleware) => {
    if (middleware.route) {
      routes.push({
        path: middleware.route.path,
        methods: Object.keys(middleware.route.methods),
      })
    } else if (middleware.name === "router") {
      middleware.handle.stack.forEach((handler) => {
        if (handler.route) {
          routes.push({
            path: middleware.regexp.source.replace("\\/?(?=\\/|$)", "") + handler.route.path,
            methods: Object.keys(handler.route.methods),
          })
        }
      })
    }
  })
  res.json({ routes })
})

// Add error handling middleware
app.use((err, req, res, next) => {
  console.error("Server error:", err)
  res.status(500).json({ message: "Internal server error", error: err.message })
})

app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`)
  console.log(`Environment: ${process.env.NODE_ENV}`)
  console.log(`Database: ${process.env.DB_HOST}/${process.env.DB_NAME}`)
  console.log(`CORS allowed origins: ${corsOptions.origin}`)
})














































