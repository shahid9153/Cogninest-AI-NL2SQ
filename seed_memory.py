import asyncio
import uuid
from vanna.core.tool import ToolContext
from vanna.core.user import User
from vanna_setup import get_vanna_agent

async def seed_memory():
    agent = get_vanna_agent()
    
    # FIX: Satisfy Pydantic by providing fake IDs and the memory reference
    context = ToolContext(
        user=User(id="default_user"),
        conversation_id=str(uuid.uuid4()),
        request_id=str(uuid.uuid4()),
        agent_memory=agent.agent_memory
    )

    # 15 Required Training Pairs covering the concepts listed in Step 5 and Step 9
    qa_pairs = [
        {
            "question": "How many patients do we have?", 
            "sql": "SELECT COUNT(*) AS total_patients FROM patients"
        },
        {
            "question": "List all doctors and their specializations",
            "sql": "SELECT name, specialization FROM doctors"
        },
        {
            "question": "Show me appointments for last month",
            "sql": "SELECT * FROM appointments WHERE appointment_date >= date('now', '-1 month')"
        },
        {
            "question": "Which doctor has the most appointments?",
            "sql": "SELECT d.name, COUNT(a.id) AS total_appointments FROM doctors d JOIN appointments a ON d.id = a.doctor_id GROUP BY d.name ORDER BY total_appointments DESC LIMIT 1"
        },
        {
            "question": "What is the total revenue?",
            "sql": "SELECT SUM(total_amount) AS total_revenue FROM invoices"
        },
        {
            "question": "Show revenue by doctor",
            "sql": "SELECT d.name, SUM(i.total_amount) AS total_revenue FROM doctors d JOIN appointments a ON d.id = a.doctor_id JOIN invoices i ON a.patient_id = i.patient_id GROUP BY d.name"
        },
        {
            "question": "How many cancelled appointments last quarter?",
            "sql": "SELECT COUNT(*) FROM appointments WHERE status = 'Cancelled' AND appointment_date >= date('now', '-3 months')"
        },
        {
            "question": "Top 5 patients by spending",
            "sql": "SELECT p.first_name, p.last_name, SUM(i.total_amount) AS total_spent FROM patients p JOIN invoices i ON p.id = i.patient_id GROUP BY p.id ORDER BY total_spent DESC LIMIT 5"
        },
        {
            "question": "Average treatment cost by specialization",
            "sql": "SELECT d.specialization, AVG(t.cost) AS avg_cost FROM doctors d JOIN appointments a ON d.id = a.doctor_id JOIN treatments t ON a.id = t.appointment_id GROUP BY d.specialization"
        },
        {
            "question": "Show monthly appointment count for the past 6 months",
            "sql": "SELECT strftime('%Y-%m', appointment_date) AS month, COUNT(*) AS appointment_count FROM appointments WHERE appointment_date >= date('now', '-6 months') GROUP BY month"
        },
        {
            "question": "Which city has the most patients?",
            "sql": "SELECT city, COUNT(*) AS patient_count FROM patients GROUP BY city ORDER BY patient_count DESC LIMIT 1"
        },
        {
            "question": "List patients who visited more than 3 times",
            "sql": "SELECT p.first_name, p.last_name, COUNT(a.id) AS visit_count FROM patients p JOIN appointments a ON p.id = a.patient_id GROUP BY p.id HAVING visit_count > 3"
        },
        {
            "question": "Show unpaid invoices",
            "sql": "SELECT * FROM invoices WHERE status != 'Paid'"
        },
        {
            "question": "What percentage of appointments are no-shows?",
            "sql": "SELECT (CAST(SUM(CASE WHEN status = 'No-Show' THEN 1 ELSE 0 END) AS FLOAT) / COUNT(*)) * 100 AS no_show_percentage FROM appointments"
        },
        {
            "question": "Show the busiest day of the week for appointments",
            "sql": "SELECT CASE CAST(strftime('%w', appointment_date) AS INTEGER) WHEN 0 THEN 'Sunday' WHEN 1 THEN 'Monday' WHEN 2 THEN 'Tuesday' WHEN 3 THEN 'Wednesday' WHEN 4 THEN 'Thursday' WHEN 5 THEN 'Friday' ELSE 'Saturday' END AS day_of_week, COUNT(*) AS appointment_count FROM appointments GROUP BY day_of_week ORDER BY appointment_count DESC LIMIT 1"
        }
    ]

    print("Seeding memory into the AI Agent...")
    for pair in qa_pairs:
        await agent.agent_memory.save_tool_usage(
            question=pair["question"],
            tool_name="RunSqlTool",
            args={"sql_query": pair["sql"]},
            context=context,
            success=True
        )
        print(f"Learned: {pair['question']}")

    print("\n✅ Memory seeded successfully! The agent now understands your schema.")

if __name__ == "__main__":
    asyncio.run(seed_memory())