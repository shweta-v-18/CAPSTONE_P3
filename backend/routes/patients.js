// const express = require('express');
// const router = express.Router();
// const db = require('../lib/db');  // ✅ Correct path


// router.get('/', async (req, res) => {
//   try {
//     const [rows] = await db.query('SELECT * FROM Patients');
//     res.json(rows);
//   } catch (err) {
//     res.status(500).json({ error: 'Server error' });
//   }
// });

// module.exports = router;


const express = require("express")
const router = express.Router()
const db = require("../lib/db") // Fixed path - db.js is in lib folder
const multer = require("multer")
const path = require("path")
const fs = require("fs")
const FormData = require("form-data")
const fetch = require("node-fetch")

// Configure multer for file uploads
const storage = multer.diskStorage({
  destination: (req, file, cb) => {
    const uploadDir = path.join(__dirname, "../uploads/mri")

    // Create directory if it doesn't exist
    if (!fs.existsSync(uploadDir)) {
      fs.mkdirSync(uploadDir, { recursive: true })
    }

    cb(null, uploadDir)
  },
  filename: (req, file, cb) => {
    const uniqueSuffix = Date.now() + "-" + Math.round(Math.random() * 1e9)
    const ext = path.extname(file.originalname)
    cb(null, "mri-" + uniqueSuffix + ext)
  },
})

const upload = multer({
  storage: storage,
  limits: { fileSize: 100 * 1024 * 1024 }, // 100MB limit for NIfTI files
  fileFilter: (req, file, cb) => {
    const allowedTypes = [".nii", ".gz", ".png", ".jpg", ".jpeg"]
    const ext = path.extname(file.originalname).toLowerCase()
    const isNifti = file.originalname.toLowerCase().includes(".nii")

    if (allowedTypes.includes(ext) || isNifti) {
      cb(null, true)
    } else {
      cb(new Error("Invalid file type. Only NIfTI (.nii, .nii.gz), PNG, JPG, and JPEG files are allowed."))
    }
  },
})

// Get all patients
router.get("/", async (req, res) => {
  try {
    const [rows] = await db.query("SELECT * FROM Patients")
    res.json(rows)
  } catch (err) {
    console.error("Error fetching patients:", err)
    res.status(500).json({ error: "Server error" })
  }
})

// Get patient by ID
router.get("/:id", async (req, res) => {
  try {
    const [rows] = await db.query("SELECT * FROM Patients WHERE patient_id = ?", [req.params.id])

    if (rows.length === 0) {
      return res.status(404).json({ message: "Patient not found" })
    }

    res.json(rows[0])
  } catch (err) {
    console.error("Error fetching patient:", err)
    res.status(500).json({ error: "Server error" })
  }
})

// Create new patient
router.post("/", async (req, res) => {
  const { name, diagnosis, doctor_id } = req.body

  if (!name) {
    return res.status(400).json({ message: "Patient name is required" })
  }

  try {
    const [result] = await db.query("INSERT INTO Patients (patient_name, doctor_id) VALUES (?, ?)", [name, doctor_id])

    res.status(201).json({
      message: "Patient created successfully",
      patient_id: result.insertId,
    })
  } catch (err) {
    console.error("Error creating patient:", err)
    res.status(500).json({ error: "Server error" })
  }
})

// Call multimodal AI inference service
async function callMultimodalInference(filePath, patientData) {
  try {
    const INFERENCE_SERVICE_URL = process.env.INFERENCE_SERVICE_URL || "http://localhost:8000"

    // Create form data
    const formData = new FormData()
    formData.append("file", fs.createReadStream(filePath))
    formData.append("age", patientData.age.toString())
    formData.append("mmse", patientData.mmse.toString())
    formData.append("gender", patientData.gender)
    formData.append("patient_name", patientData.patient_name)

    console.log(`Calling multimodal inference service at ${INFERENCE_SERVICE_URL}/predict`)

    // Call inference service with longer timeout for processing
    const response = await fetch(`${INFERENCE_SERVICE_URL}/predict`, {
      method: "POST",
      body: formData,
      headers: formData.getHeaders(),
      timeout: 600000, // 10 minutes timeout for processing
    })

    if (!response.ok) {
      const errorText = await response.text()
      throw new Error(`Inference service error: ${response.statusText} - ${errorText}`)
    }

    const result = await response.json()
    return result
  } catch (error) {
    console.error("Error calling multimodal inference service:", error)
    throw error
  }
}

// Upload MRI scan for a patient with multimodal AI analysis
router.post("/:id/scans", upload.single("scan"), async (req, res) => {
  const patientId = req.params.id
  const { data_type, age, mmse, gender } = req.body

  console.log("Upload request received:", { patientId, data_type, age, mmse, gender })
  console.log("File info:", req.file ? { name: req.file.filename, size: req.file.size } : "No file")

  if (!req.file) {
    return res.status(400).json({ message: "No file uploaded" })
  }

  if (!data_type || !["Longitudinal", "Single Point"].includes(data_type)) {
    return res.status(400).json({ message: "Valid data_type is required (Longitudinal or Single Point)" })
  }

  if (!age || !mmse || !gender) {
    return res.status(400).json({ message: "Age, MMSE, and gender are required for multimodal AI analysis" })
  }

  // Validate input ranges
  const ageNum = Number.parseFloat(age)
  const mmseNum = Number.parseFloat(mmse)

  if (isNaN(ageNum) || ageNum < 0 || ageNum > 120) {
    return res.status(400).json({ message: "Age must be between 0 and 120" })
  }

  if (isNaN(mmseNum) || mmseNum < 0 || mmseNum > 30) {
    return res.status(400).json({ message: "MMSE score must be between 0 and 30" })
  }

  if (!["male", "female"].includes(gender.toLowerCase())) {
    return res.status(400).json({ message: "Gender must be 'male' or 'female'" })
  }

  try {
    // Check if patient exists
    const [patients] = await db.query("SELECT * FROM Patients WHERE patient_id = ?", [patientId])

    if (patients.length === 0) {
      return res.status(404).json({ message: "Patient not found" })
    }

    const patient = patients[0]
    console.log("Found patient:", patient)

    // Save scan info to database - FIXED TABLE NAME
    const filePath = req.file.path.replace(/\\/g, "/")
    const scanDate = new Date().toISOString().split("T")[0]

    console.log("Inserting scan record...")
    const [result] = await db.query(
      "INSERT INTO MRI_Scans (patient_id, scan_date, file_path, file_name, file_size, file_type, data_type, mmse_score) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
      [patientId, scanDate, filePath, req.file.filename, req.file.size, req.file.mimetype, data_type, mmseNum],
    )

    const scanId = result.insertId
    console.log("Scan record created with ID:", scanId)

    // Call multimodal AI inference service
    try {
      console.log("Starting multimodal AI analysis...")

      const aiResult = await callMultimodalInference(filePath, {
        age: ageNum,
        mmse: mmseNum,
        gender: gender.toLowerCase(),
        patient_name: patient.patient_name,
      })

      console.log("AI analysis completed successfully")

      // Store analysis results - FIXED TABLE NAME
      await db.query("INSERT INTO Analysis_Results (scan_id, confidence_score, analysis_date) VALUES (?, ?, ?)", [
        scanId,
        aiResult.confidence_score,
        new Date(),
      ])

      res.status(201).json({
        message: "MRI scan uploaded and analyzed successfully with multimodal AI",
        scan_id: scanId,
        ai_analysis: {
          predicted_diagnosis: aiResult.predicted_diagnosis,
          confidence_score: aiResult.confidence_score,
          class_probabilities: aiResult.class_probabilities,
          predicted_volumes: aiResult.predicted_volumes,
          risk_assessment: aiResult.risk_assessment,
          feature_importance: aiResult.feature_importance,
          has_xai_visualization: !!aiResult.xai_visualization,
        },
      })
    } catch (aiError) {
      console.error("Multimodal AI analysis failed:", aiError)

      // Update scan status to indicate AI analysis failed
      await db.query("UPDATE MRI_Scans SET upload_status = 'failed' WHERE scan_id = ?", [scanId])

      res.status(201).json({
        message: "MRI scan uploaded successfully, but multimodal AI analysis failed",
        scan_id: scanId,
        warning: "AI analysis unavailable - manual review required",
        error: aiError.message,
      })
    }
  } catch (err) {
    console.error("Error uploading scan:", err)
    res.status(500).json({ error: "Server error", details: err.message })
  }
})

// Get all scans for a patient - FIXED TABLE NAME
router.get("/:id/scans", async (req, res) => {
  const patientId = req.params.id

  try {
    const [scans] = await db.query("SELECT * FROM MRI_Scans WHERE patient_id = ? ORDER BY scan_date DESC", [patientId])

    res.json(scans)
  } catch (err) {
    console.error("Error fetching scans:", err)
    res.status(500).json({ error: "Server error" })
  }
})

// Get scan details with multimodal AI analysis - FIXED TABLE NAMES
router.get("/scans/:scanId", async (req, res) => {
  const scanId = req.params.scanId

  try {
    // Get scan details
    const [scans] = await db.query("SELECT * FROM MRI_Scans WHERE scan_id = ?", [scanId])

    if (scans.length === 0) {
      return res.status(404).json({ message: "Scan not found" })
    }

    const scan = scans[0]

    // Get hippocampal volumes
    const [volumes] = await db.query("SELECT * FROM Hippocampal_Volumes WHERE scan_id = ?", [scanId])

    // Get XAI visualization with AI results
    const [visualizations] = await db.query("SELECT * FROM XAI_Visualizations WHERE scan_id = ?", [scanId])

    // Get report
    const [reports] = await db.query("SELECT * FROM Reports WHERE scan_id = ?", [scanId])

    // Get analysis results
    const [analysisResults] = await db.query("SELECT * FROM Analysis_Results WHERE scan_id = ?", [scanId])

    res.json({
      scan,
      hippocampal_volumes: volumes.length > 0 ? volumes[0] : null,
      xai_visualization: visualizations.length > 0 ? visualizations[0] : null,
      report: reports.length > 0 ? reports[0] : null,
      analysis_results: analysisResults.length > 0 ? analysisResults[0] : null,
    })
  } catch (err) {
    console.error("Error fetching scan details:", err)
    res.status(500).json({ error: "Server error" })
  }
})

module.exports = router
