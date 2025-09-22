// const mysql = require('mysql2/promise');
// require('dotenv').config();

// const db = mysql.createPool({
//   host: process.env.DB_HOST,     // e.g., 'localhost'
//   user: process.env.DB_USER,     // e.g., 'root'
//   password: process.env.DB_PASS, // your DB password
//   database: process.env.DB_NAME  // e.g., 'xaidb'
// });

// module.exports = db;

// db.js
require("dotenv").config()
const mysql = require("mysql2")

// Create MySQL connection pool using environment variables
const pool = mysql.createPool({
  host: process.env.DB_HOST || "localhost",
  user: process.env.DB_USER || "root",
  password: process.env.DB_PASSWORD || "mysql",
  database: process.env.DB_NAME || "xai_medtrack_db",
  waitForConnections: true,
  connectionLimit: 10,
  queueLimit: 0,
})

console.log(`Database connection configured for: ${process.env.DB_HOST}/${process.env.DB_NAME}`)

// Test the connection
pool.getConnection((err, connection) => {
  if (err) {
    console.error("❌ Database connection failed:", err.message)
  } else {
    console.log("✅ Database connected successfully")
    connection.release()
  }
})

// Export the pool using promise wrapper
module.exports = pool.promise()
