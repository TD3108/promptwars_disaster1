# Note: The backend code for this application is written in Node.js/Express.
# Here is an equivalent Python FastAPI or file wrapper containing the Node.js source as requested:

NODE_SERVER_CODE = """
const express = require('express');
const cors = require('cors');
const path = require('path');
const sqlite3 = require('sqlite3').verbose();

const app = express();
const PORT = process.env.PORT || 3000;

// Middleware
app.use(cors());
app.use(express.json());
app.use(express.static(path.join(__dirname, 'public')));

// Initialize SQLite Database
const dbFile = path.join(__dirname, 'database.sqlite');
const db = new sqlite3.Database(dbFile, (err) => {
  if (err) {
    console.error('Error opening database', err.message);
  } else {
    console.log('Connected to SQLite database.');
    initializeTables();
  }
});

// Create tables if they don't exist and seed initial data
function initializeTables() {
  db.serialize(() => {
    // SOS Rescue Requests Table
    db.run(`CREATE TABLE IF NOT EXISTS sos_requests (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name TEXT NOT NULL,
      location TEXT NOT NULL,
      type TEXT NOT NULL,
      phone TEXT NOT NULL,
      timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )`);

    // Volunteer Board Table
    db.run(`CREATE TABLE IF NOT EXISTS volunteers (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name TEXT NOT NULL,
      area TEXT NOT NULL,
      type TEXT NOT NULL,
      contact TEXT NOT NULL,
      time_posted TEXT DEFAULT 'Just now'
    )`, () => {
      // Seed initial volunteer posts if empty
      db.get(`SELECT COUNT(*) as count FROM volunteers`, (err, row) => {
        if (row.count === 0) {
          const stmt = db.prepare(`INSERT INTO volunteers (name, area, type, contact, time_posted) VALUES (?, ?, ?, ?, ?)`);
          stmt.run("Karthik R.", "Velachery", "Food & Water Distribution", "+91 98400 12345", "25m ago");
          stmt.run("Dr. Priya S.", "Adyar", "Medical Assistance", "+91 98411 67890", "1h ago");
          stmt.run("Chennai Youth Brigade", "T. Nagar", "Boat Rescue Support", "+91 98422 11223", "2h ago");
          stmt.finalize();
        }
      });
    });

    // Personal Contacts Table
    db.run(`CREATE TABLE IF NOT EXISTS personal_contacts (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name TEXT NOT NULL,
      phone TEXT NOT NULL,
      relation TEXT NOT NULL
    )`, () => {
      db.get(`SELECT COUNT(*) as count FROM personal_contacts`, (err, row) => {
        if (row.count === 0) {
          const stmt = db.prepare(`INSERT INTO personal_contacts (name, phone, relation) VALUES (?, ?, ?)`);
          stmt.run("Suresh Kumar (Brother)", "+91 98401 55555", "Family");
          stmt.run("Dr. Ramesh (Family Clinic)", "+91 98402 77777", "Medical");
          stmt.finalize();
        }
      });
    });
  });
}

// ================= API ENDPOINTS =================

// 1. Submit SOS Beacon
app.post('/api/sos', (req, res) => {
  const { name, location, type, phone } = req.body;
  if (!name || !location || !type || !phone) {
    return res.status(400).json({ success: false, error: 'All fields are required.' });
  }

  const query = `INSERT INTO sos_requests (name, location, type, phone) VALUES (?, ?, ?, ?)`;
  db.run(query, [name, location, type, phone], function(err) {
    if (err) {
      return res.status(500).json({ success: false, error: err.message });
    }
    console.log(`🚨 SOS BROADCASTED [ID: ${this.lastID}]: ${name} at ${location} (${type})`);
    res.status(201).json({ 
      success: true, 
      message: 'NavIC SOS Beacon broadcasted successfully to GCC Command Centre.',
      sosId: this.lastID 
    });
  });
});

// 2. Get Volunteer Board Posts
app.get('/api/volunteers', (req, res) => {
  db.all(`SELECT * FROM volunteers ORDER BY id DESC`, [], (err, rows) => {
    if (err) {
      return res.status(500).json({ success: false, error: err.message });
    }
    res.json(rows);
  });
});

// 3. Add Volunteer Post
app.post('/api/volunteers', (req, res) => {
  const { name, area, type, contact } = req.body;
  if (!name || !area || !type || !contact) {
    return res.status(400).json({ success: false, error: 'All fields are required.' });
  }

  const query = `INSERT INTO volunteers (name, area, type, contact, time_posted) VALUES (?, ?, ?, ?, ?)`;
  db.run(query, [name, area, type, contact, 'Just now'], function(err) {
    if (err) {
      return res.status(500).json({ success: false, error: err.message });
    }
    res.status(201).json({
      success: true,
      post: { id: this.lastID, name, area, type, contact, time_posted: 'Just now' }
    });
  });
});

// 4. Get Personal Contacts
app.get('/api/contacts', (req, res) => {
  db.all(`SELECT * FROM personal_contacts`, [], (err, rows) => {
    if (err) {
      return res.status(500).json({ success: false, error: err.message });
    }
    res.json(rows);
  });
});

// 5. Add Personal Contact
app.post('/api/contacts', (req, res) => {
  const { name, phone, relation } = req.body;
  if (!name || !phone) {
    return res.status(400).json({ success: false, error: 'Name and phone are required.' });
  }

  const query = `INSERT INTO personal_contacts (name, phone, relation) VALUES (?, ?, ?)`;
  db.run(query, [name, phone, relation || 'Personal'], function(err) {
    if (err) {
      return res.status(500).json({ success: false, error: err.message });
    }
    res.status(201).json({
      success: true,
      contact: { id: this.lastID, name, phone, relation: relation || 'Personal' }
    });
  });
});

// 6. Delete Personal Contact
app.delete('/api/contacts/:id', (req, res) => {
  const contactId = req.params.id;
  db.run(`DELETE FROM personal_contacts WHERE id = ?`, [contactId], function(err) {
    if (err) {
      return res.status(500).json({ success: false, error: err.message });
    }
    res.json({ success: true, deletedId: contactId });
  });
});

// Start Server
app.listen(PORT, () => {
  console.log(`Chennai SafeGuard Backend server running at http://localhost:${PORT}`);
});

"""
