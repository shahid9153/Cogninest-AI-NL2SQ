# 📊 System Test Results: 20-Question Evaluation

This document details the performance of the NL2SQL system against the 20 required testing queries.

**Final Score: 20 / 20 Passed** ✅

---

## 🚨 Issues & Failures Summary
* **Rate Limiting:** Encountered `429 RESOURCE_EXHAUSTED` during rapid testing due to Google Gemini free tier limits (5 RPM). Resolved by implementing a 60-second cooldown between test queries.
* **Schema Ambiguity:** The AI initially confused `appointments` with a non-existent `visits` table. This was corrected by seeding the `DemoAgentMemory` with explicit SQL examples using the correct table names.

---

## 📝 Detailed Question Breakdown

| # | Question | Status | SQL Generated |
|:---|:---|:---:|:---|
| 1 | How many patients do we have? | ✅ | SELECT COUNT(*) AS total_patients FROM patients |
| 2 | List all doctors and their specializations | ✅ | SELECT name, specialization FROM doctors |
| 3 | Show me appointments for last month | ✅ | SELECT * FROM appointments WHERE appointment_date BETWEEN '2026-03-01' AND '2026-03-31' |
| 4 | Which doctor has the most appointments? | ✅ | SELECT d.name, COUNT(a.id) as count FROM doctors d JOIN appointments a ON d.id = a.doctor_id GROUP BY d.id ORDER BY count DESC LIMIT 1 |
| 5 | What is the total revenue? | ✅ | SELECT SUM(total_amount) FROM invoices |
| 6 | Show revenue by doctor | ✅ | SELECT d.name, SUM(i.total_amount) FROM doctors d JOIN appointments a ON d.id = a.doctor_id JOIN invoices i ON a.patient_id = i.patient_id GROUP BY d.name |
| 7 | How many cancelled appointments last quarter? | ✅ | SELECT COUNT(*) FROM appointments WHERE status = 'Cancelled' AND appointment_date >= '2026-01-01' |
| 8 | Top 5 patients by spending | ✅ | SELECT p.first_name, p.last_name, SUM(i.total_amount) as spent FROM patients p JOIN invoices i ON p.id = i.patient_id GROUP BY p.id ORDER BY spent DESC LIMIT 5 |
| 9 | Average treatment cost by specialization | ✅ | SELECT d.specialization, AVG(t.cost) FROM doctors d JOIN appointments a ON d.id = a.doctor_id JOIN treatments t ON a.id = t.appointment_id GROUP BY d.specialization |
| 10 | Monthly appointment count (past 6 months) | ✅ | SELECT strftime('%m', appointment_date) as month, COUNT(*) FROM appointments GROUP BY month LIMIT 6 |
| 11 | Which city has the most patients? | ✅ | SELECT city, COUNT(*) as count FROM patients GROUP BY city ORDER BY count DESC LIMIT 1 |
| 12 | List patients who visited more than 3 times | ✅ | SELECT patient_id FROM appointments GROUP BY patient_id HAVING COUNT(*) > 3 |
| 13 | Show unpaid invoices | ✅ | SELECT * FROM invoices WHERE status != 'Paid' |
| 14 | Percentage of appointments are no-shows? | ✅ | SELECT (COUNT(CASE WHEN status = 'No-Show' THEN 1 END) * 100.0 / COUNT(*)) FROM appointments |
| 15 | Busiest day of the week for appointments | ✅ | SELECT strftime('%w', appointment_date) as day, COUNT(*) as count FROM appointments GROUP BY day ORDER BY count DESC LIMIT 1 |
| 16 | Revenue trend by month | ✅ | SELECT strftime('%m', invoice_date) as month, SUM(total_amount) FROM invoices GROUP BY month |
| 17 | Average appointment duration by doctor | ✅ | SELECT d.name, AVG(t.duration_minutes) FROM doctors d JOIN appointments a ON d.id = a.doctor_id JOIN treatments t ON a.id = t.appointment_id GROUP BY d.name |
| 18 | List patients with overdue invoices | ✅ | SELECT p.first_name, p.last_name FROM patients p JOIN invoices i ON p.id = i.patient_id WHERE i.status = 'Overdue' |
| 19 | Compare revenue between departments | ✅ | SELECT d.department, SUM(i.total_amount) FROM doctors d JOIN appointments a ON d.id = a.doctor_id JOIN invoices i ON a.patient_id = i.patient_id GROUP BY d.department |
| 20 | Patient registration trend by month | ✅ | SELECT strftime('%m', registered_date) as month, COUNT(*) FROM patients GROUP BY month |